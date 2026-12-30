#!/usr/bin/env python3
"""Checks that a jar can run on every Minecraft version of its line, although it was compiled against one of them.

    python3 scripts/check_links.py [dist/hidden-talents-fabric-26.x-1.0.0.jar ...]

Looks up every Minecraft class, method and field that the jar uses in each version's own client jar, which is downloaded
from Mojang and kept in build/minecraft. Without arguments it checks the 26.x jars in dist/. Older versions have other
names at runtime, but those jars only run on the one version they were compiled against. Only needs Python itself.
"""
import functools
import hashlib
import json
import pathlib
import struct
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
CACHE = ROOT / 'build/minecraft'


def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def client_jar(version):
    path = CACHE / f'{version}.jar'
    if not path.exists():
        listed = {v['id']: v['url'] for v in json.loads(fetch(MANIFEST))['versions']}
        download = json.loads(fetch(listed[version]))['downloads']['client']
        data = fetch(download['url'])
        if hashlib.sha1(data).hexdigest() != download['sha1']:
            raise SystemExit(f'the download of Minecraft {version} is damaged')
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path


def parse(data):
    """Class file to (name, parents, fields, methods, what it uses). See chapter 4 of the JVM specification."""
    count, at, pool = struct.unpack_from('>H', data, 8)[0], 10, {}
    index = 1
    while index < count:
        tag = data[at]
        if tag == 1:
            size = struct.unpack_from('>H', data, at + 1)[0]
            pool[index] = data[at + 3:at + 3 + size].decode('utf-8', 'surrogatepass') if b'\xc0\x80' not in data[at + 3:at + 3 + size] else ''
            at += 3 + size
        elif tag in (7, 8, 16, 19, 20):
            pool[index] = (tag, struct.unpack_from('>H', data, at + 1)[0])
            at += 3
        elif tag == 15:
            at += 4
        elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
            pool[index] = (tag, *struct.unpack_from('>HH', data, at + 1))
            at += 5
        else:
            index += 1
            at += 9
        index += 1

    def class_name(i):
        return pool[pool[i][1]] if i else None

    this, parent, interfaces = struct.unpack_from('>HHH', data, at + 2)
    parents = [class_name(parent)] + [class_name(struct.unpack_from('>H', data, at + 8 + 2 * i)[0]) for i in range(interfaces)]
    at += 8 + 2 * interfaces
    members = []
    for _ in range(2):
        found, amount = set(), struct.unpack_from('>H', data, at)[0]
        at += 2
        for _ in range(amount):
            _, member, kind, attributes = struct.unpack_from('>HHHH', data, at)
            at += 8
            found.add((pool[member], pool[kind]))
            for _ in range(attributes):
                at += 6 + struct.unpack_from('>I', data, at + 2)[0]
        members.append(found)
    uses = set()
    for entry in pool.values():
        if isinstance(entry, tuple) and entry[0] in (9, 10, 11):
            member = pool[entry[2]]
            uses.add((class_name(entry[1]), pool[member[1]], pool[member[2]], entry[0] == 9))
        elif isinstance(entry, tuple) and entry[0] == 7:
            uses.add((pool[entry[1]], None, None, False))
    return class_name(this), [p for p in parents if p], members[0], members[1], uses


class Game:
    def __init__(self, version):
        self.version, self.jar = version, zipfile.ZipFile(client_jar(version))
        self.names = set(self.jar.namelist())

    @functools.lru_cache(maxsize=None)
    def load(self, name):
        return parse(self.jar.read(f'{name}.class')) if f'{name}.class' in self.names else None

    def has(self, owner, member, kind, is_field):
        """Whether a class or one of its parents has it. Parents outside of Minecraft get the benefit of the doubt."""
        # Every object has these. Loaders give some classes one of their own, which is not in Minecraft's file then.
        if (member, kind) in (('equals', '(Ljava/lang/Object;)Z'), ('hashCode', '()I'), ('toString', '()Ljava/lang/String;')):
            return True
        loaded = self.load(owner)
        if loaded is None:
            return not owner.startswith('net/minecraft/')
        if (member, kind) in loaded[2 if is_field else 3]:
            return True
        return any(self.has(parent, member, kind, is_field) for parent in loaded[1] if parent != 'java/lang/Object')


def main():
    jars = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((ROOT / 'dist').glob('hidden-talents-*-26.x-*.jar'))
    if not jars:
        raise SystemExit('There are no 26.x jars in dist/. Run ./gradlew build first.')
    versions = next(t['minecraft'] for t in json.loads((ROOT / 'targets.json').read_text()) if t['line'] == '26.x')
    games = [Game(version) for version in versions]
    broken = 0
    for jar in jars:
        uses = {}
        with zipfile.ZipFile(jar) as archive:
            for name in archive.namelist():
                if name.endswith('.class'):
                    own, *_, used = parse(archive.read(name))
                    for use in used:
                        if use[0].lstrip('[').removeprefix('L').startswith('net/minecraft/'):
                            uses.setdefault(use, own.split('/')[-1])
        for game in games:
            for (owner, member, kind, is_field), user in sorted(uses.items(), key=str):
                owner = owner.lstrip('[').removeprefix('L').removesuffix(';')
                ok = f'{owner}.class' in game.names if member is None else game.has(owner, member, kind, is_field)
                if not ok:
                    broken += 1
                    print(f'{jar.name} on {game.version}: {user} uses {owner}{"" if member is None else "." + member + " " + kind}, which is not there')
        print(f'{jar.name}: {len(uses)} links checked on {", ".join(versions)}')
    raise SystemExit(1 if broken else 0)


if __name__ == '__main__':
    main()

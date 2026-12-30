#!/usr/bin/env python3
"""Tries out every talent on a real server, with a jar from dist/selftest in its mods folder.

    ./gradlew build -Pselftest
    python3 scripts/smoke_test.py <fabric|forge|neoforge> <minecraft version> [--only 'clock\\..*'] [--loader-version x]

A jar built with -Pselftest has a fake player in it that right-clicks its way through all talents, see
common/src/selftest. This script installs the server into the work folder (kept for next time), starts it, and reads what
the fake player reports. Then it starts the server once more with the jar from dist/, the one that players get, to see that
it loads without complaints. This runs on Linux and macOS. On Windows, use WSL.

Needs the right Java for that Minecraft version, in JAVA_HOME_17_X64 / _21_ / _25_ (as on GitHub's runners) or JAVA_HOME.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FABRIC_LOADER, FABRIC_INSTALLER = '0.20.1', '2.0.1'
FLAGS = ('-Xmx1200M', '-XX:+UseSerialGC', '-XX:TieredStopAtLevel=1')
# Ours to worry about if one of these shows up next to the mod's name.
TROUBLE = re.compile(r'ERROR|WARN|Exception|Couldn.t|Failed|Unknown', re.I)


def download(url, path):
    if path.exists():
        return path
    for attempt in range(5):
        try:
            # Forge's site turns away Python's default user agent.
            request = urllib.request.Request(url, headers={'User-Agent': 'hidden-talents-smoke-test'})
            with urllib.request.urlopen(request, timeout=60) as response:
                part = path.with_suffix('.part')
                part.write_bytes(response.read())
                part.rename(path)
                return path
        except OSError as error:
            print(f'  download failed ({error}), trying again', flush=True)
            time.sleep(4 * (attempt + 1))
    raise SystemExit(f'could not download {url}')


def java_home(version):
    for home in (os.environ.get(f'JAVA_HOME_{version}_X64'), f'/usr/lib/jvm/java-{version}-openjdk-amd64', os.environ.get('JAVA_HOME')):
        if home and pathlib.Path(home, 'bin', 'java').exists():
            return pathlib.Path(home)
    raise SystemExit(f'Java {version} not found')


def install(loader, minecraft, version, work, java, extra):
    """Returns the command that starts the server."""
    if loader == 'fabric':
        base = 'https://meta.fabricmc.net/v2/versions/loader'
        download(f'{base}/{minecraft}/{FABRIC_LOADER}/{FABRIC_INSTALLER}/server/jar', work / 'server-launch.jar')
        return [java / 'bin' / 'java', *FLAGS, *extra, '-jar', 'server-launch.jar', 'nogui']
    if not (work / 'run.sh').exists():
        if loader == 'forge':
            url = f'https://maven.minecraftforge.net/net/minecraftforge/forge/{minecraft}-{version}/forge-{minecraft}-{version}-installer.jar'
        elif minecraft == '1.20.1':
            url = f'https://maven.neoforged.net/releases/net/neoforged/forge/{version}/forge-{version}-installer.jar'
        else:
            url = f'https://maven.neoforged.net/releases/net/neoforged/neoforge/{version}/neoforge-{version}-installer.jar'
        installer = download(url, work / 'installer.jar')
        for attempt in range(4):
            result = subprocess.run([java / 'bin' / 'java', '-jar', installer.name, '--installServer'], cwd=work, capture_output=True, text=True)
            if result.returncode == 0 and (work / 'run.sh').exists():
                break
            print(f'  install failed, trying again: {result.stdout[-200:]!r}', flush=True)
            time.sleep(5)
        else:
            raise SystemExit('could not install the server')
    (work / 'user_jvm_args.txt').write_text('\n'.join((*FLAGS, *extra, '')))
    return ['bash', 'run.sh', 'nogui']


def run(command, work, java, seconds, until):
    """Runs the server until it stops, or stops it once a line matches. Returns its log and whether it got that far."""
    env = dict(os.environ, JAVA_HOME=str(java), PATH=f'{java}/bin:{os.environ["PATH"]}')
    server = subprocess.Popen([str(c) for c in command], cwd=work, env=env, text=True, errors='replace', bufsize=1,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    late = threading.Timer(seconds, lambda: os.killpg(server.pid, signal.SIGKILL))
    late.start()
    log, reached = [], False
    try:
        for line in server.stdout:
            log.append(line.rstrip())
            if not reached and re.search(until, line):
                reached = True
                try:
                    server.stdin.write('stop\n')
                    server.stdin.flush()
                except OSError:
                    pass
        server.wait()
    finally:
        late.cancel()
    return log, reached


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def prepare(loader, minecraft, version, work, jar, extra, properties=()):
    """Sets up a server with an empty world. Returns the command that starts it, its Java, and its port."""
    name = {'fabric': 'Fabric', 'forge': 'Forge', 'neoforge': 'NeoForge'}[loader]
    target = target_for(loader, minecraft)
    (work / 'mods').mkdir(parents=True, exist_ok=True)
    java, port = java_home(target['java']), free_port()
    print(f'{name} {minecraft} ({version}) with {jar.name}', flush=True)
    command = install(loader, minecraft, version, work, java, extra)

    shutil.rmtree(work / 'world', ignore_errors=True)
    use_jar(jar, work)
    if loader == 'fabric':
        for old in (work / 'mods').glob('fabric-api-*.jar'):
            if old.name != f'fabric-api-{version}.jar':
                old.unlink()
        download(f'https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{version}/fabric-api-{version}.jar', work / 'mods' / f'fabric-api-{version}.jar')
    # Running this script means agreeing to https://aka.ms/MinecraftEULA for the test server.
    (work / 'eula.txt').write_text('eula=true\n')
    (work / 'server.properties').write_text('\n'.join((
        'level-type=minecraft\\:flat', 'generate-structures=false', 'spawn-monsters=false',
        'online-mode=false', 'server-ip=127.0.0.1', f'server-port={port}', 'view-distance=4', 'simulation-distance=4',
        'spawn-animals=true', 'spawn-npcs=true', 'pause-when-empty-seconds=-1', 'max-tick-time=-1', 'difficulty=normal', *properties, '')))
    return command, java, port


def target_for(loader, minecraft):
    name = {'fabric': 'Fabric', 'forge': 'Forge', 'neoforge': 'NeoForge'}[loader]
    return next(t for t in json.loads((ROOT / 'targets.json').read_text()) if minecraft in t['minecraft'] and name in t['loaders'])


def server_version(loader, minecraft):
    return json.loads((ROOT / 'scripts' / 'servers.json').read_text())[loader][minecraft]


def finished_jar(target, folder):
    jars = sorted(folder.glob(f'hidden-talents-{target["loader"]}-{target["line"]}-*.jar'))
    if len(jars) != 1:
        raise SystemExit(f'expected one jar for {target["loader"]} {target["line"]} in {folder}, found {len(jars)}')
    return jars[0]


def use_jar(jar, work):
    for old in (work / 'mods').glob('hidden-talents*.jar'):
        old.unlink()
    shutil.copy(jar, work / 'mods')


def complaints(log, work):
    """Lines where something went wrong with the mod. Paths don't count: the project's own folder is named after it."""
    lines = (line.replace(str(work.resolve()), '').replace(str(ROOT), '') for line in log)
    return [line for line in lines if re.search(r'hidden.?talents', line, re.I) and TROUBLE.search(line) and '[selftest]' not in line]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('loader', choices=('fabric', 'forge', 'neoforge'))
    parser.add_argument('minecraft')
    parser.add_argument('--only', default='', help='a pattern for the talents to try, such as clock\\..*')
    parser.add_argument('--jar', type=pathlib.Path, help='try this jar instead of the ones in dist/')
    parser.add_argument('--loader-version', help='default: the one in servers.json')
    parser.add_argument('--work', default=str(ROOT / 'build' / 'smoke'))
    args = parser.parse_args()
    version = args.loader_version or server_version(args.loader, args.minecraft)
    work = pathlib.Path(args.work) / f'{args.loader}-{args.minecraft}{"-" + version if args.loader_version else ""}'
    target = target_for(args.loader, args.minecraft)
    failed = 0

    command, java, _ = prepare(args.loader, args.minecraft, version, work, args.jar or finished_jar(target, ROOT / 'dist' / 'selftest'),
                               ('-Dhiddentalents.selftest=true', f'-Dhiddentalents.selftest.only={args.only}'))
    log, _ = run(command, work, java, 400, r'^\b$')
    (work / 'selftest.log').write_text('\n'.join(log))
    results = [line.split('[selftest] ', 1)[1] for line in log if '[selftest] ' in line]
    for line in results:
        if line.startswith('FAIL') or args.only:
            print('  ' + line)
    if not results or not results[-1].startswith('DONE'):
        failed += 1
        print('\n'.join(log[-40:]))
        print('  FAIL the tests did not get to the end')
    failed += sum(line.startswith('FAIL') for line in results)

    logs = [log]
    if not args.jar and not args.only:
        command, java, _ = prepare(args.loader, args.minecraft, version, work, finished_jar(target, ROOT / 'dist'), ())
        log, started = run(command, work, java, 240, r'Done \(')
        (work / 'start.log').write_text('\n'.join(log))
        logs.append(log)
        if not started:
            failed += 1
            print('\n'.join(log[-40:]))
            print('  FAIL the server did not start with the finished jar')
    for line in dict.fromkeys(line for log in logs for line in complaints(log, work)):
        failed += 1
        print('  FAIL in the log: ' + line[:240])
    name = {'fabric': 'Fabric', 'forge': 'Forge', 'neoforge': 'NeoForge'}[args.loader]
    print(f'{name} {args.minecraft}: {results[-1] if results else "nothing"}, {failed} problems', flush=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

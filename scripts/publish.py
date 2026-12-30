#!/usr/bin/env python3
"""Uploads the jars in dist/ to CurseForge, one file per loader and Minecraft line.

    python3 scripts/publish.py --dry-run
    python3 scripts/publish.py --type beta --line 26.x --loader fabric

The API token comes from the environment variable CURSEFORGE_TOKEN and the project's number from CURSEFORGE_PROJECT_ID.
With --dry-run nothing is uploaded, and it works without those two. docs/publishing.md has the steps for GitHub.

Everything is checked before the first upload. What went up is written to build/published, so running the same command
again after a failure goes on where it stopped. Only needs Python itself. targets.json says which jar runs on what.
"""
import argparse
import hashlib
import html
import http.client
import json
import os
import pathlib
import re
import socket
import sys
import time
import tomllib
import urllib.error
import urllib.request
import uuid
import zipfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = 'https://minecraft.curseforge.com/api'
PAGE = 'https://www.curseforge.com/minecraft/mc-mods/hidden-talents'
REPOSITORY = 'https://github.com/ISenseHostility/Hidden-Talents'
TOKENS = 'https://legacy.curseforge.com/account/api-tokens'
ON_GITHUB = os.environ.get('GITHUB_ACTIONS') == 'true'
# Where a loader looks for the mod's name and version.
MOD_FILES = {'fabric': 'fabric.mod.json', 'forge': 'META-INF/mods.toml', 'neoforge': 'META-INF/neoforge.mods.toml'}
# Only in jars built with -Pselftest.
SELFTEST = 'io/github/isensehostility/hiddentalents/SelfTest.class'
# Seconds to wait before trying again. After the last one it gives up.
WAITS = (5, 20, 60)
LONGEST_WAIT = 300
HINTS = {
    401: f'The token is wrong or was revoked. Make a new one at {TOKENS} and save it as the secret CURSEFORGE_TOKEN.',
    403: 'The token may not upload to this project. Check the number in CURSEFORGE_PROJECT_ID, and that the token is from a member of the project.',
    404: 'Check the number in CURSEFORGE_PROJECT_ID. It is on the right side of the project page.',
}


class Problem(Exception):
    """Something the author has to fix. The text says what."""


class Failure(Problem):
    """A request that didn't work out.

    untouched: whether it is certain that CurseForge did nothing with the request.
    passing: whether it may work a little later.
    """

    def __init__(self, text, untouched, passing, wait=None):
        super().__init__(text)
        self.untouched, self.passing, self.wait = untouched, passing, wait


class NoRedirects(urllib.request.HTTPRedirectHandler):
    """Python would send the token along to wherever a redirect points."""

    def redirect_request(self, *args):
        return None


def say(text=''):
    print(text, flush=True)


def complain(problem):
    say(f'\n::error title=Publishing stopped::{problem}' if ON_GITHUB else f'\nError: {problem}')


# --- Requests ---

def send(method, path, token, body=None, content_type=None):
    """Sends one request, once. Returns the answer."""
    def tidy(text):
        """One short sentence, and never with the token in it, whatever the server sends back."""
        text = ' '.join(str(text).replace(token, '(token)').split())[:300]
        return text if text.endswith(('.', '!', '?')) else text + '.'

    where = f'{method} {path}'
    headers = {'X-Api-Token': token, 'User-Agent': 'hidden-talents-publisher', 'Accept': 'application/json'}
    if content_type:
        headers['Content-Type'] = content_type
    request = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.build_opener(NoRedirects).open(request, timeout=300 if body else 60) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        try:
            answer = error.read().decode(errors='replace')
        except (OSError, http.client.HTTPException):
            answer = ''
        try:
            answer = json.loads(answer)['errorMessage']
        except (ValueError, KeyError, TypeError):
            pass
        text = f'CurseForge answered {error.code} to {where}: {tidy(answer or "no explanation")}'
        if error.code == 401 or method == 'POST' and error.code in HINTS:
            text += f' {HINTS[error.code]}'
        after = error.headers.get('Retry-After', '')
        # 429 is the doorman: too many requests, this one was not let in. 503 with Retry-After says the same in other words.
        # A 503 without it, and 500, 502 and 504, can also come from a gateway that passed the request on and then lost the
        # server behind it. The upload may have gone through.
        turned_away = error.code == 429 or error.code == 503 and bool(after)
        raise Failure(text, untouched=error.code < 500 or turned_away, passing=turned_away or error.code >= 500,
                      wait=min(int(after), LONGEST_WAIT) if after.isdecimal() else None) from None
    except urllib.error.URLError as error:
        # Without a connection nothing was sent. Everything else, such as a timeout, may have happened after the last byte.
        nothing_sent = isinstance(error.reason, (ConnectionRefusedError, socket.gaierror))
        raise Failure(f'Could not reach CurseForge for {where}: {tidy(error.reason)}', untouched=nothing_sent, passing=True) from None
    except ValueError:
        raise Failure(f'CurseForge answered {where} with something that is not JSON.', untouched=False, passing=True) from None
    except (OSError, http.client.HTTPException) as error:
        raise Failure(f'The connection broke during {where}: {tidy(str(error) or type(error).__name__)}', untouched=False, passing=True) from None


def call(method, path, token, body=None, content_type=None):
    """Sends a request, and again if it fails, but only where that can't do harm.

    Asking for a list twice is fine. Uploading twice makes two files on the project page, and CurseForge has no request to
    look up what is there. So an upload is only sent again after an answer that means it was never looked at: no connection
    at all, 429, or 503 with a Retry-After. See send() for why not after other errors.
    """
    for wait in (*WAITS, None):
        try:
            return send(method, path, token, body, content_type)
        except Failure as failure:
            if wait is None or not failure.passing or not (method == 'GET' or failure.untouched):
                raise
            wait = wait if failure.wait is None else failure.wait
            say(f'    {failure} Trying again in {wait} seconds.')
            time.sleep(wait)


def kind_of(name):
    """The version type a name belongs to. CurseForge has 1.21.1 three times: for mods, for Bukkit plugins and for add-ons."""
    if name in ('Client', 'Server'):
        return 'environment'
    if name in ('Fabric', 'Forge', 'NeoForge'):
        return 'modloader'
    if name.startswith('Java '):
        return 'java'
    return 'minecraft-' + '-'.join(name.split('.')[:2])


def look_up(names, token):
    """Version names to CurseForge's numbers for them."""
    kinds = {kind['slug']: kind['id'] for kind in call('GET', '/game/version-types', token)}
    versions = call('GET', '/game/versions', token)
    ids, wrong = {}, []
    for name in names:
        found = [v['id'] for v in versions if v['name'] == name and v['gameVersionTypeID'] == kinds.get(kind_of(name), -1)]
        if len(found) == 1:
            ids[name] = found[0]
        else:
            wrong.append(f'{name} ({"listed more than once" if found else "not listed"} under {kind_of(name)})')
    if wrong:
        raise Problem(f'CurseForge does not know what is meant by: {", ".join(wrong)}. '
                      'A new Minecraft version can take a while to appear there. The names come from targets.json.')
    return ids


# --- What to upload ---

def mod_version():
    version = re.search(r'^mod_version=(.+)$', (ROOT / 'gradle.properties').read_text(), re.M)[1].strip()
    if not re.fullmatch(r'[\w.+-]+', version):
        raise Problem(f'mod_version in gradle.properties looks wrong: {version}')
    return version


def changelog_for(version):
    """The section of CHANGELOG.md with the version as its heading, without the heading."""
    path = ROOT / 'CHANGELOG.md'
    text = path.read_text() if path.exists() else ''
    section = re.search(rf'^## +\[?v?{re.escape(version)}\]?(?:[ \t][^\n]*)?\n(.*?)(?=^## |\Z)', text + '\n', re.M | re.S)
    if not section or not section[1].strip():
        raise Problem(f'CHANGELOG.md has nothing under "## {version}". Write what is new there, or fill in the changelog box.')
    # Links to other files here don't work on another site.
    return re.sub(r'\]\((?![a-z]+:|#)(?:\./)?([^)\s]+)\)', rf']({REPOSITORY}/blob/main/\1)', section[1].strip())


def plan(line, loader, version):
    """The files to upload, oldest Minecraft version first, so that the newest ends up on top of the project page."""
    everything = json.loads((ROOT / 'targets.json').read_text())
    files = []
    for target in everything:
        if line in ('all', target['line']) and loader in ('all', target['loader']):
            name = f'{target["loader"]}-{target["line"]}'
            files.append({
                'name': name,
                'line': target['line'],
                'loader': target['loader'],
                'jar': ROOT / 'dist' / f'hidden-talents-{name}-{version}.jar',
                'title': f'Hidden Talents {version} [{" & ".join(target["loaders"])} {target["line"]} LTS]',
                'versions': [*target['minecraft'], *target['loaders'], f'Java {target["java"]}', 'Client', 'Server'],
                'needs': ['fabric-api'] if target['loader'] == 'fabric' else [],
            })
    if not files:
        for target in everything:
            if line == target['line'] and loader in (name.lower() for name in target['loaders']):
                raise Problem(f'There is no {loader} jar for {line}. The {target["loader"]} jar is for both, so publish that one.')
        names = ', '.join(target['loader'] + '-' + target['line'] for target in everything)
        raise Problem(f'There is no {loader} jar for {line}. targets.json has: {names}')
    return files


def check_jars(files, version):
    """Looks for missing, extra, damaged and mixed-up jars."""
    known = {f'hidden-talents-{t["loader"]}-{t["line"]}-{version}.jar' for t in json.loads((ROOT / 'targets.json').read_text())}
    there = {path.name for path in (ROOT / 'dist').glob('*.jar')}
    wrong = []
    if missing := [item['jar'].name for item in files if item['jar'].name not in there]:
        wrong.append(f'missing: {", ".join(missing)}')
    if extra := sorted(there - known):
        wrong.append(f'not part of {version}: {", ".join(extra)}')
    if wrong:
        raise Problem(f'dist/ does not have the right jars. {"; ".join(wrong)}. Delete dist/ and run ./gradlew build.')
    for item in files:
        try:
            with zipfile.ZipFile(item['jar']) as jar:
                if damaged := jar.testzip():
                    raise Problem(f'{item["jar"].name} is damaged: {damaged}')
                if SELFTEST in jar.namelist():
                    raise Problem(f'{item["jar"].name} was built with -Pselftest. That one is not for players.')
                about = jar.read(MOD_FILES[item['loader']]).decode()
                about = json.loads(about) if item['loader'] == 'fabric' else tomllib.loads(about)['mods'][0]
        except (zipfile.BadZipFile, zlib.error, KeyError, IndexError, ValueError, EOFError) as error:
            raise Problem(f'{item["jar"].name} is not a finished {item["loader"]} mod: {error}') from None
        if about.get('version') != version:
            raise Problem(f'{item["jar"].name} says that it is version {about.get("version")}, not {version}.')


def metadata(item, ids, release_type, changelog):
    data = {
        'changelog': changelog,
        'changelogType': 'markdown',
        'displayName': item['title'],
        'gameVersions': [ids[name] for name in item['versions']],
        'releaseType': release_type,
    }
    if item['needs']:
        data['relations'] = {'projects': [{'slug': slug, 'type': 'requiredDependency'} for slug in item['needs']]}
    return data


def upload(project, token, item, data):
    """Returns the number of the new file."""
    boundary = uuid.uuid4().hex
    body = b''.join((
        f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\nContent-Type: application/json\r\n\r\n'.encode(),
        json.dumps(data).encode(),
        f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{item["jar"].name}"\r\n'
        'Content-Type: application/java-archive\r\n\r\n'.encode(),
        item['jar'].read_bytes(),
        f'\r\n--{boundary}--\r\n'.encode(),
    ))
    answer = call('POST', f'/projects/{project}/upload-file', token, body, f'multipart/form-data; boundary={boundary}')
    if not isinstance(answer, dict) or not isinstance(answer.get('id'), int):
        raise Failure('CurseForge took the upload but did not say which number the file got.', untouched=False, passing=False)
    return answer['id']


# --- Keeping track ---

class Record:
    """Which files are up, so that a second attempt doesn't upload them again. A file without a number may or may not be up."""

    def __init__(self, project, version):
        self.path = ROOT / 'build' / 'published' / f'{project}-{version}.json'
        try:
            self.files = json.loads(self.path.read_text()) if self.path.exists() else {}
            self.files.items()
        except (ValueError, AttributeError):
            raise Problem(f'{self.path} is damaged. It lists what is already on CurseForge. Compare it with the project page, then delete it.') from None

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        part = self.path.with_suffix('.part')
        part.write_text(json.dumps(self.files, indent='\t') + '\n')
        part.replace(self.path)

    def begin(self, name):
        """Written before the upload, in case this script gets stopped in the middle of it."""
        self.files[name] = None
        self.save()

    def finish(self, name, number):
        self.files[name] = number
        self.save()

    def forget(self, name):
        del self.files[name]
        self.save()


def dashboard(project):
    return f'https://authors.curseforge.com/#/projects/{project}/files'


def report(files, record, project):
    """Says what is up, what isn't, and how to go on. Returns whether everything is up."""
    up = [item for item in files if record.files.get(item['name'])]
    unclear = [item for item in files if item['name'] in record.files and not record.files[item['name']]]
    left = [item for item in files if item['name'] not in record.files]
    if up:
        say('\nOn CurseForge:')
        for item in up:
            say(f'    {item["name"]}: file {record.files[item["name"]]}, {PAGE}/files/{record.files[item["name"]]}')
    if unclear:
        say('\nMaybe on CurseForge, because the upload broke off before there was an answer:')
        for item in unclear:
            say(f'    {item["name"]}')
        say(f'Look for it at {dashboard(project)}')
        say('If it is there, all is well. If not, ' + (
            'start a new run for ' + ', and one for '.join(f'Minecraft {item["line"]}, loader {item["loader"]}' for item in unclear) + '.' if ON_GITHUB
            else f'delete its line from {record.path.relative_to(ROOT)} and run the same command again.'))
    if left and not up and not unclear:
        say('\nNothing was uploaded.')
    elif left:
        say('\nNot on CurseForge:')
        for item in left:
            say(f'    {item["name"]}')
        if ON_GITHUB:
            say('To publish the rest, choose "Re-run failed jobs" in this run. It skips everything above.')
            say('If you have to change a file in the repository first, start a new run for each of these instead. '
                'A run for everything would upload the others a second time.')
            for item in left:
                say(f'    Minecraft {item["line"]}, loader {item["loader"]}')
        else:
            say('To publish the rest, run the same command again. It skips everything above.')
    return not left and not unclear


def summary(files, record, project, version, dry_run, error):
    """The page that GitHub shows for the run."""
    if not (path := os.environ.get('GITHUB_STEP_SUMMARY')):
        return
    lines = [f'## Hidden Talents {html.escape(version)} on CurseForge{" (dry run)" if dry_run else ""}', '']
    if error:
        lines += [f'**It stopped:** {html.escape(error)}', '']
    lines += ['| File | Runs on | Size | Result |', '|---|---|---:|---|']
    for item in files:
        number = record.files.get(item['name'])
        result = (f'[File {number}]({PAGE}/files/{number})' if number
                  else f'Unclear, [look for it]({dashboard(project)})' if item['name'] in record.files
                  else 'Not uploaded' if error or not dry_run else 'Ready')
        size = f'{item["jar"].stat().st_size / 1024:.0f} KB' if item['jar'].is_file() else ''
        lines.append(f'| {item["title"].replace("[", "&#91;").replace("]", "&#93;")}<br>`{item["jar"].name}` | {", ".join(item["versions"])} | {size} | {result} |')
    if dry_run and not error:
        lines += ['', 'Nothing was uploaded. The log has every request. To publish, start the workflow again without the dry run.']
    elif not dry_run:
        lines += ['', f'New files show up in the [author dashboard]({dashboard(project)}) at once. The links above work when CurseForge has approved them.']
    with open(path, 'a', encoding='utf-8') as out:
        out.write('\n'.join(lines) + '\n')


def show(project, item, ids, release_type):
    """Prints an upload instead of doing it."""
    names = {name: ids[name] if ids else f'(number of {name})' for name in item['versions']}
    say(f'POST {API}/projects/{project}/upload-file')
    say('    X-Api-Token: (hidden)')
    say('    Content-Type: multipart/form-data')
    say('    metadata: ' + json.dumps(metadata(item, names, release_type, '(the text above)'), ensure_ascii=False))
    say(f'    file: {item["jar"].name}, {item["jar"].stat().st_size} bytes, sha256 {hashlib.sha256(item["jar"].read_bytes()).hexdigest()}')
    if ids:
        say('    where ' + ', '.join(f'{number} is {name}' for name, number in names.items()))


def publish(args, token, project):
    version = mod_version()
    # GitHub's form has a single-line box, so \n stands for a line break.
    changelog = args.changelog.strip().replace('\\n', '\n') or changelog_for(version)
    files = plan(args.line, args.loader, version)
    if args.check:
        say(f'Hidden Talents {version}, {len(files)} of the jars: {", ".join(item["name"] for item in files)}\n\n{changelog}')
        return True

    if token and not re.fullmatch(r'[!-~]+', token):
        raise Problem('CURSEFORGE_TOKEN has a space or a line break in it. Save it again, with nothing but the token.')
    if project and not re.fullmatch('[0-9]+', project):
        raise Problem('CURSEFORGE_PROJECT_ID has to be a number. It is on the right side of the project page.')
    if not args.dry_run:
        where = ' Add it under Settings > Secrets and variables > Actions.' if ON_GITHUB else ''
        if not token:
            raise Problem(f'CURSEFORGE_TOKEN is not set.{where} Tokens are made at {TOKENS}')
        if not project:
            raise Problem(f'CURSEFORGE_PROJECT_ID is not set.{where} It is the number on the right side of the project page.')

    record, error = Record(project or 'no-project', version), ''
    project = project or '(CURSEFORGE_PROJECT_ID)'
    try:
        check_jars(files, version)
        names = list(dict.fromkeys(name for item in files for name in item['versions']))
        if args.dry_run:
            say(f'Changelog:\n\n{changelog}\n')
            for path in ('/game/version-types', '/game/versions'):
                say(f'GET {API}{path}\n    X-Api-Token: (hidden)')
            say('    These two only read, so they are sent in a dry run too.' if token
                else '    Not sent, because there is no token. The names of the versions are not checked.')
        ids = look_up(names, token) if token else None
        if not args.dry_run:
            say(f'Publishing Hidden Talents {version} to project {project} as {args.type}.')

        for item in files:
            say()
            if item['name'] in record.files:
                number = record.files[item['name']]
                say(f'{item["title"]}\n    skipped, {f"it is already up as file {number}" if number else "an earlier attempt may have uploaded it"}')
            elif args.dry_run:
                show(project, item, ids, args.type)
            else:
                say(f'{item["title"]}\n    {item["jar"].name}, for {", ".join(item["versions"])}')
                record.begin(item['name'])
                try:
                    number = upload(project, token, item, metadata(item, ids, args.type, changelog))
                except Failure as failure:
                    if failure.untouched:
                        record.forget(item['name'])
                    raise
                record.finish(item['name'], number)
                say(f'    uploaded as file {number}')
    except Problem as problem:
        error = str(problem)
        complain(problem)
    except KeyboardInterrupt:
        error = 'Someone stopped it.'
        complain(error)
    finally:
        summary(files, record, project, version, args.dry_run, error)
        done = True if args.dry_run else report(files, record, project)
    if args.dry_run:
        say('\nDry run: nothing was uploaded.')
    return done and not error


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--type', choices=('release', 'beta', 'alpha'), default='release')
    parser.add_argument('--line', default='all', help='only this Minecraft line: 1.20.1, 1.21.1 or 26.x')
    parser.add_argument('--loader', default='all', help='only this loader: fabric, forge or neoforge')
    parser.add_argument('--changelog', default='', help='default: the section of CHANGELOG.md for mod_version')
    parser.add_argument('--dry-run', action='store_true', help='print the uploads instead of doing them')
    parser.add_argument('--check', action='store_true', help='only check the choices and the changelog, before there are jars')
    args = parser.parse_args()
    try:
        done = publish(args, os.environ.get('CURSEFORGE_TOKEN', '').strip(), os.environ.get('CURSEFORGE_PROJECT_ID', '').strip())
    except Problem as problem:
        complain(problem)
        done = False
    sys.exit(0 if done else 1)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Plays the mod in the real game, with the mouse and the keyboard, on a server with the finished jar from dist/.

    python3 scripts/client_test.py <fabric|forge|neoforge> <minecraft version>

scripts/smoke_test.py tries every talent, but its player is a fake one that lives on the server. This checks what that one
can't: that the client sends the clicks, that tooltips show up, and that clicks which aren't ours still do what they always did.

Gradle starts the game once, to find out how. After that the game is started directly, so that it can join the server.
Needs Linux with Xvfb, xdotool and ImageMagick, and Mesa's software drivers, for the newest versions the one for Vulkan. Screenshots go to the work folder.
"""
import argparse
import fcntl
import os
import pathlib
import queue
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

import smoke_test
from smoke_test import ROOT

WIDTH, HEIGHT, GUI = 1280, 720, 2
OPTIONS = ('pauseOnLostFocus:false', 'onboardAccessibility:false', 'tutorialStep:none', 'joinedFirstServer:true',
           'skipMultiplayerWarning:true', 'rawMouseInput:false', f'guiScale:{GUI}', 'renderDistance:4', 'simulationDistance:5',
           'maxFps:60', 'soundCategory_master:0.0', 'narrator:0', 'graphicsMode:0', 'fov:0.0', 'chatVisibility:2')


class Server:
    def __init__(self, command, work, java):
        env = dict(os.environ, JAVA_HOME=str(java), PATH=f'{java}/bin:{os.environ["PATH"]}')
        self.process = subprocess.Popen([str(c) for c in command], cwd=work, env=env, text=True, errors='replace', bufsize=1,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        self.lines, self.fresh, self.count = [], queue.Queue(), 0
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            self.lines.append(line.rstrip())
            self.fresh.put(line)
        self.fresh.put(None)

    def wait_for(self, pattern, seconds):
        """Everything up to the first line that matches."""
        seen, end = [], time.time() + seconds
        while True:
            try:
                line = self.fresh.get(timeout=max(0.01, end - time.time()))
            except queue.Empty:
                raise TimeoutError(f'no {pattern!r} after {seconds} s') from None
            if line is None:
                raise TimeoutError(f'the server stopped while waiting for {pattern!r}')
            seen.append(line)
            if re.search(pattern, line):
                return seen

    def run(self, *commands):
        """Runs commands and returns what the server printed."""
        self.count += 1
        token = f'sync-{self.count}-'
        self.process.stdin.write('\n'.join(commands) + f'\nsay {token}\n')
        self.process.stdin.flush()
        return self.wait_for(token, 30)

    def check(self, condition):
        return any('yes-it-is' in line for line in self.run(f'execute {condition} run say yes-it-is'))

    def stop(self):
        if self.process.poll() is None:
            try:
                self.process.stdin.write('stop\n')
                self.process.stdin.flush()
                self.process.wait(60)
            except (OSError, subprocess.TimeoutExpired):
                self.process.kill()


def run_folder(loader, line):
    base = ROOT / 'versions' / line / loader
    return base / ('runs/main/client' if loader == 'forge' and line != '1.20.1' else 'run')


def children(pid):
    found = []
    for task in pathlib.Path(f'/proc/{pid}/task').glob('*/children'):
        try:
            pids = task.read_text().split()
        except OSError:
            # That thread ended just now.
            continue
        for child in pids:
            found += [int(child), *children(int(child))]
    return found


def learn_command(loader, minecraft, work):
    """Lets Gradle start the game, copies its command line and environment, and stops it again."""
    line = smoke_test.target_for(loader, minecraft)['line']
    folder = run_folder(loader, line)
    properties = []
    if line == '26.x':
        version = smoke_test.server_version(loader, minecraft)
        version = f'{minecraft}-{version}' if loader == 'forge' else version
        properties = [f'-Pminecraft_26={minecraft}', f'-P{"fabric_api" if loader == "fabric" else loader}_26={version}']
    environment = dict(os.environ, JAVA_HOME=str(smoke_test.java_home(25)), DISPLAY=':none', LIBGL_ALWAYS_SOFTWARE='1')
    # Two builds at once in one folder get in each other's way.
    (ROOT / 'build').mkdir(exist_ok=True)
    with open(ROOT / 'build' / 'gradle.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for attempt in range(5):
            with open(work / 'gradle.log', 'w') as log:
                gradle = subprocess.Popen(['./gradlew', '--no-daemon', '--console=plain', *properties, f':{loader}-{line}:runClient'],
                                          cwd=ROOT, env=environment, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            seen = None
            try:
                while gradle.poll() is None:
                    # The game is the only Java that runs in the run folder. Some loaders start it from another Java there.
                    for pid in reversed(children(gradle.pid)):
                        try:
                            if pathlib.Path(os.readlink(f'/proc/{pid}/cwd')) != folder or 'java' not in os.readlink(f'/proc/{pid}/exe'):
                                continue
                            command = pathlib.Path(f'/proc/{pid}/cmdline').read_bytes().decode().split('\0')[:-1]
                            variables = pathlib.Path(f'/proc/{pid}/environ').read_bytes().decode().split('\0')
                        except OSError:
                            continue
                        seen = keep_argument_files(command, work), dict(v.split('=', 1) for v in variables if '=' in v)
                        return seen
                    time.sleep(0.05)
            finally:
                stop_group(gradle)
            print(f'  Gradle did not start the game, trying again: {(work / "gradle.log").read_text()[-300:]!r}', flush=True)
            time.sleep(60)
    raise SystemExit('Gradle never started the game')


def keep_argument_files(command, work):
    """Gradle throws away the files that hold long arguments when the game stops."""
    kept = []
    for i, part in enumerate(command):
        path = pathlib.Path(part[1:]) if part.startswith('@') else None
        if path and path.is_file():
            copy = work / f'arguments-{i}.txt'
            shutil.copy(path, copy)
            part = f'@{copy}'
        kept.append(part)
    return kept


def stop_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


class Game:
    """One player: a game in a window of its own, and the hands on its mouse and keyboard."""

    def __init__(self, name, command, environment, folder, work):
        self.name, self.command, self.environment, self.folder, self.work = name, command, environment, folder, work
        self.process = self.screen = None
        self.pictures = 0

    def start(self, port):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / 'options.txt').write_text('\n'.join(OPTIONS) + '\n')
        (self.folder / 'config').mkdir(exist_ok=True)
        fml = self.folder / 'config' / 'fml.toml'
        settings = re.sub(r'(?m)^earlyWindowControl.*\n?', '', fml.read_text()) if fml.exists() else ''
        fml.write_text('earlyWindowControl = false\n' + settings)

        if self.screen is None:
            read, write = os.pipe()
            self.screen = subprocess.Popen(['Xvfb', '-displayfd', str(write), '-screen', '0', f'{WIDTH}x{HEIGHT}x24', '+extension', 'GLX', '+render', '-noreset'],
                                           pass_fds=(write,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            os.close(write)
            with os.fdopen(read) as number:
                self.display = ':' + number.readline().strip()
            self.runtime = tempfile.mkdtemp(prefix='hidden-talents-')
        environment = dict(self.environment, DISPLAY=self.display, LIBGL_ALWAYS_SOFTWARE='1', XDG_RUNTIME_DIR=self.runtime)
        # Without this, the newest versions don't open a window on a machine without a graphics card.
        environment['JAVA_TOOL_OPTIONS'] = os.environ.get('JAVA_TOOL_OPTIONS', '') + ' -Drenderpearl.vulkan.allowcpudevice=1'
        command = [self.command[0], *(part for part in self.command[1:] if not part.startswith('-Xmx'))]
        command.insert(1, '-Xmx2G')
        if '--username' in command:
            at = command.index('--username')
            del command[at:at + 2]
        command += ['--username', self.name, '--width', str(WIDTH), '--height', str(HEIGHT), '--quickPlayMultiplayer', f'127.0.0.1:{port}']
        self.log = open(self.work / f'{self.name}.log', 'a')
        self.process = subprocess.Popen(command, cwd=self.folder, env=environment, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)

    def alive(self):
        return self.process is not None and self.process.poll() is None

    def stop(self):
        """Pulls the plug, like a crash or a lost connection."""
        if self.process:
            stop_group(self.process)
            self.process = None

    def close(self):
        self.stop()
        if self.screen:
            stop_group(self.screen)
            shutil.rmtree(self.runtime, ignore_errors=True)

    def hands(self, *arguments):
        return subprocess.run(['xdotool', *map(str, arguments)], env=dict(os.environ, DISPLAY=self.display), capture_output=True, text=True).stdout

    def focus(self):
        """There is no window manager, so nobody else gives the window the keyboard."""
        for window in self.hands('search', '--onlyvisible', '--name', '.').split():
            self.hands('windowmove', window, 0, 0)
            self.hands('windowfocus', window)

    def tap(self, key, seconds=0.12):
        self.hands('keydown', key)
        time.sleep(seconds)
        self.hands('keyup', key)

    def click(self, button, seconds=0.12):
        self.hands('mousedown', button)
        time.sleep(seconds)
        self.hands('mouseup', button)

    def point(self, x, y, width=176, height=166):
        """Moves the mouse to a spot in an inventory screen, in the screen's own pixels."""
        left, top = (WIDTH // GUI - width) // 2, (HEIGHT // GUI - height) // 2
        self.hands('mousemove', (left + x) * GUI, (top + y) * GUI)
        time.sleep(0.25)

    def picture(self, what):
        self.pictures += 1
        path = self.work / f'{self.name}-{self.pictures:02}-{what}.png'
        subprocess.run(['import', '-window', 'root', str(path)], env=dict(os.environ, DISPLAY=self.display), capture_output=True)


class Play:
    """What the player does, and what should come of it. The floor is at 99, and the player looks south from 8.5 100 8.5."""

    def __init__(self, server, player, port):
        self.server, self.player, self.port, self.passed, self.failed = server, player, port, 0, []

    def report(self, what, ok):
        print(f'  {"ok    " if ok else "FAILED"} {what}', flush=True)
        self.passed += ok
        if not ok:
            self.failed.append(what)
            self.player.picture('failed-' + re.sub(r'\W+', '-', what))

    @staticmethod
    def until(test, seconds):
        end = time.time() + seconds
        while time.time() < end:
            if test():
                return True
            time.sleep(0.1)
        return bool(test())

    def spot(self, axis):
        for line in self.server.run(f'data get entity One Pos[{axis}]'):
            if match := re.search(r'entity data: (-?[\d.]+(?:E-?\d+)?)d', line):
                return float(match[1])
        return None

    def has(self, item):
        """How many the player carries. Counting them takes nothing away."""
        for line in self.server.run(f'clear One {item} 0'):
            if match := re.search(r'Found (\d+) matching', line):
                return int(match[1])
        return 0

    def effect(self, name):
        """data get prints the active effects, whatever they're called in this version."""
        lines = self.server.run('data get entity One active_effects', 'data get entity One ActiveEffects')
        numbers = {'jump_boost': 8, 'night_vision': 16}
        return any(f'minecraft:{name}"' in line or re.search(rf'\bId: {numbers.get(name, -1)}\b', line) for line in lines)

    def glows(self, tag):
        lines = self.server.run(f'data get entity @e[tag={tag},limit=1] active_effects', f'data get entity @e[tag={tag},limit=1] ActiveEffects')
        return any('minecraft:glowing"' in line or re.search(r'\bId: 24\b', line) for line in lines)

    def join(self):
        seen = len(self.server.lines)
        self.player.start(self.port)
        joined = self.until(lambda: not self.player.alive() or any('One joined the game' in line for line in self.server.lines[seen:]), 240)
        if not joined or not self.player.alive():
            raise TimeoutError('the player never joined')

        # The world is on the screen once a key does something.
        def awake():
            self.player.focus()
            before = self.spot(1)
            self.player.hands('keydown', 'space')
            moved = self.until(lambda: before is not None and abs((self.spot(1) or before) - before) > 0.2, 1.5)
            self.player.hands('keyup', 'space')
            return moved
        if not self.until(awake, 120):
            raise TimeoutError('the player does not listen to the keyboard')
        time.sleep(1)

    def scene(self, *commands, hold='air', off='air', pitch=0):
        """Clears the stage, then puts something in the hands and lets the player look."""
        # The second one is for what the first ones drop. It would end up in the player's hands.
        self.server.run('kill @e[type=!player]', 'kill @e[type=item]', 'fill 0 99 0 16 99 16 stone', 'fill 0 100 0 16 106 16 air', 'clear One', 'effect clear One', *commands,
                        f'item replace entity One weapon.mainhand with {hold}', f'item replace entity One weapon.offhand with {off}',
                        f'tp One 8.5 100 8.5 0 {pitch}')
        time.sleep(0.8)

    def click(self, what, condition, sneak=False, seconds=6):
        """Right-clicks, and once more if a slow machine missed it."""
        ok = False
        for _ in range(3):
            if sneak:
                self.player.hands('keydown', 'shift')
                time.sleep(0.4)
            self.player.click(3)
            ok = self.until(condition, seconds)
            if sneak:
                self.player.hands('keyup', 'shift')
            if ok:
                break
        self.report(what, ok)
        time.sleep(0.3)

    def block(self, x, y, z, block):
        return self.server.check(f'if block {x} {y} {z} {block}')

    def tooltip(self):
        self.scene(hold='nautilus_shell')
        self.server.run('give One poisonous_potato 5', 'give One dragon_egg', 'give One clock')
        self.player.tap('e')
        time.sleep(1.5)
        # The hotbar's slots in the inventory screen.
        for slot, item in enumerate(('nautilus-shell', 'poisonous-potato', 'dragon-egg', 'clock')):
            self.player.point(16 + 18 * slot, 150)
            if slot == 0:
                self.player.picture('tooltip-closed')
            self.player.hands('keydown', 'shift')
            time.sleep(0.5)
            self.player.picture(f'tooltip-{item}')
            self.player.hands('keyup', 'shift')
        self.player.tap('e')
        time.sleep(0.5)

    def all(self):
        s = self.server
        s.run('gamemode survival One')
        self.tooltip()

        self.scene(hold='rabbit_hide 5')
        self.click('a right-click on nothing: rabbit hide makes you jump higher', lambda: self.effect('jump_boost') and self.has('rabbit_hide') == 4)
        self.player.picture('hare-steps')

        self.scene('setblock 8 100 10 farmland[moisture=7]', hold='poisonous_potato 5', pitch=19)
        self.click('a right-click on a block: a poisonous potato grows', lambda: self.block(8, 101, 10, 'potatoes'))

        self.scene('setblock 8 101 10 stone', 'setblock 8 101 11 stone', 'setblock 8 100 11 stone', hold='poisonous_potato 5', pitch=55)
        self.click('sneaking on the ground: the stink trap', lambda: self.has('poisonous_potato') == 4, sneak=True)
        self.player.picture('stink-trap')

        self.scene('summon cow 8.5 100 10.5 {NoAI:1b,Silent:1b}', hold='torchflower 5', pitch=15)
        self.click('a right-click on a mob', lambda: self.has('torchflower') == 4)

        self.scene('setblock 8 101 10 dragon_egg', 'setblock 8 100 10 stone', 'summon husk 5.5 100 13.5 {NoAI:1b,Silent:1b,Tags:["it"]}')
        self.click('an empty hand on the dragon egg: it roars and stays', lambda: self.glows('it') and self.block(8, 101, 10, 'dragon_egg'), sneak=True)
        self.player.picture('dragon-roar')

        self.scene('setblock 8 101 10 fletching_table', hold='flint 5')
        s.run('give One stick 5', 'give One feather 5')
        self.click('flint on the fletching table: six arrows', lambda: self.has('arrow') == 6 and self.has('flint') == 4)

        self.scene(off='torchflower', hold='stick')
        self.report('a torchflower in the off hand: night vision', self.until(lambda: self.effect('night_vision'), 8))

        self.scene('summon cow 8.5 100 14.5 {NoAI:1b,Silent:1b,Tags:["it"]}', hold='spyglass')
        self.player.hands('mousedown', 3)
        seen = self.until(lambda: self.glows('it'), 8)
        time.sleep(1)
        self.player.picture('spyglass')
        self.player.hands('mouseup', 3)
        self.report('looking at a mob through the spyglass: it glows', seen)

        # Clicks that aren't ours.
        self.scene('setblock 8 101 10 barrel', hold='glow_ink_sac 5')
        self.player.click(3)
        time.sleep(1)
        self.player.picture('barrel')
        # An open screen swallows the key for jumping.
        before = self.spot(1)
        self.player.hands('keydown', 'space')
        jumped = self.until(lambda: abs((self.spot(1) or before) - before) > 0.2, 1.5)
        self.player.hands('keyup', 'space')
        self.report('a barrel still opens with a glow ink sac in the hand', not jumped and self.has('glow_ink_sac') == 5)
        self.player.tap('Escape')
        time.sleep(0.5)

        self.scene(hold='fletching_table', pitch=45)
        self.click('a fletching table can still be placed', lambda: self.has('fletching_table') == 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('loader', choices=('fabric', 'forge', 'neoforge'))
    parser.add_argument('minecraft')
    parser.add_argument('--work', default=str(ROOT / 'build' / 'client'))
    args = parser.parse_args()
    # Relative names would be looked up in the game's folder.
    base = pathlib.Path(args.work).resolve() / f'{args.loader}-{args.minecraft}'
    shutil.rmtree(base / 'pictures', ignore_errors=True)
    work = base / 'pictures'
    work.mkdir(parents=True)
    command, environment = learn_command(args.loader, args.minecraft, base)
    target = smoke_test.target_for(args.loader, args.minecraft)
    start, java, port = smoke_test.prepare(args.loader, args.minecraft, smoke_test.server_version(args.loader, args.minecraft),
                                           base / 'server', smoke_test.finished_jar(target, ROOT / 'dist'), (), ('spawn-protection=0',))
    server = Server(start, base / 'server', java)
    player = Game('One', command, environment, base / 'One', work)
    play = Play(server, player, port)
    try:
        server.wait_for(r'Done \(', 240)
        # Only one of the two names for that rule is right in each version.
        server.run('whitelist off', 'difficulty easy', 'time set 6000', 'gamerule doDaylightCycle false', 'gamerule minecraft:advance_time false', 'forceload add 0 0 16 16')
        server.run('fill 0 99 0 16 99 16 stone', 'fill 0 100 0 16 110 16 air', 'setworldspawn 8 100 8')
        play.join()
        play.all()
        play.report('the game is still running', player.alive())
    except (TimeoutError, OSError) as error:
        play.report(str(error), False)
        print('\n'.join(server.lines[-15:]))
    finally:
        player.close()
        server.stop()
    (base / 'server.log').write_text('\n'.join(server.lines))
    logs = server.lines + (work / 'One.log').read_text(errors='replace').splitlines()
    trouble = smoke_test.complaints(logs, base)
    play.report('no complaints about the mod in the logs', not trouble)
    for text in trouble[:8]:
        print('      ' + text[:220])
    print(f'{args.loader} {args.minecraft} in the game: {play.passed} passed, {len(play.failed)} failed. Look at the pictures in {work}', flush=True)
    sys.exit(1 if play.failed else 0)


if __name__ == '__main__':
    main()

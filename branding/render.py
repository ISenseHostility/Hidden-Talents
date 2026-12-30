#!/usr/bin/env python3
"""Draws all the pictures in this folder again. Needs Pillow and numpy.

    python3 branding/render.py                  everything
    python3 branding/render.py banner footer    only these

Every name is a module in src/ with a function render(out). It gets this folder and writes its pictures into it.
The output is deterministic: rendering twice gives the same bytes.
"""
import argparse
import importlib
import os
import pathlib
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'src'
NAMES = ['banner', 'logo', 'headers', 'badges', 'footer', 'scenes', 'items_a', 'items_b', 'items_c']


def draw(name, out):
    """Runs one module. Returns its name, the seconds it took, the files it wrote and the error, if any."""
    sys.dont_write_bytecode = True
    if str(SRC) not in sys.path:
        sys.path.insert(0, str(SRC))
    start = time.time()
    try:
        import kit
        kit.WRITTEN.clear()
        importlib.import_module(name).render(pathlib.Path(out))
        return name, time.time() - start, [str(p) for p in kit.WRITTEN], None
    except Exception:
        return name, time.time() - start, [], traceback.format_exc()


def main():
    parser = argparse.ArgumentParser(description='Draws the branding of Hidden Talents.')
    parser.add_argument('names', nargs='*', metavar='name', help=f'what to draw: {", ".join(NAMES)} (default: all)')
    parser.add_argument('--out', type=pathlib.Path, default=HERE, help='write to another folder')
    args = parser.parse_args()
    unknown = [n for n in args.names if n not in NAMES]
    if unknown:
        parser.error(f'no such name: {", ".join(unknown)}. Choose from {", ".join(NAMES)}')
    wanted = args.names or NAMES
    found = [n for n in wanted if (SRC / f'{n}.py').exists()]
    for name in wanted:
        if name not in found:
            print(f'{name}: skipped, src/{name}.py is missing')
    if not found:
        return 0

    out = args.out.resolve()
    failed, total = [], 0
    with ProcessPoolExecutor(max_workers=min(3, len(found), os.cpu_count() or 1)) as pool:
        for name, seconds, files, error in pool.map(draw, found, [str(out)] * len(found)):
            print(f'{name}: {"FAILED" if error else "done"} in {seconds:.1f} s')
            if error:
                failed.append(name)
                print(error)
            for file in map(pathlib.Path, files):
                size = file.stat().st_size
                total += size
                shown = file.relative_to(out) if file.is_relative_to(out) else file
                print(f'  {size / 1024:8.1f} KB  {shown}')
    print(f'{total / 1024:.0f} KB in all')
    if failed:
        print(f'failed: {", ".join(failed)}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

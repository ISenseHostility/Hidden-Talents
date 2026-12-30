#!/usr/bin/env python3
"""Writes everything that is derived from talents.json: recipes, tooltips, and the tables in the README and docs/curseforge.html.

    python3 scripts/generate.py            write the files
    python3 scripts/generate.py --check    only say which files are out of date

Only needs Python itself.
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESOURCES = ROOT / 'common/src/main/resources'
RAW = 'https://raw.githubusercontent.com/ISenseHostility/Hidden-Talents/main/branding'
LINES = ('1.20.1', '1.21.1', '26.x')
ITEMS = json.loads((ROOT / 'talents.json').read_text())['items']
GROUPS = {
    'forgotten': ('Forgotten', 'Items that had no real use at all.'),
    'single': ('One-trick ponies', 'Items that were only ever good for one thing.'),
    'double': ('Understudies', 'Items with a use or two that rarely came up.'),
    'sniffer': ('Sniffer finds', 'All that digging, for a flower.'),
}
NAMES = {'disc_fragment_5': 'Disc Fragment', 'heart_of_the_sea': 'Heart of the Sea', 'dragon_breath': "Dragon's Breath", 'furnace_minecart': 'Minecart with Furnace'}
HOW = {
    'use': 'Right-click', 'sneak_use': 'Sneak + right-click', 'block': 'Right-click a block', 'sneak_block': 'Sneak + right-click a block',
    'entity': 'Right-click a mob', 'with': 'Right-click it', 'offhand': 'Off hand', 'carry': 'In your inventory', 'look': 'Look through it', 'craft': 'Craft',
}
SHORT_HOW = {**HOW, 'block': 'Right-click', 'sneak_block': 'Sneak + right-click', 'entity': 'Right-click', 'carry': 'Carry it', 'look': 'Look'}


def name(item):
    return NAMES.get(item['id']) or item['id'].replace('_', ' ').title()


def title(talent):
    return talent['id'].replace('_', ' ').capitalize()


def since(item):
    return item.get('since', '1.20.1')


def in_line(item, line):
    """Whether all versions of a line have the item. Recipes with an item that is missing would be errors in the log."""
    first = since(item)
    return line in LINES[LINES.index('26.x' if first.startswith('26.') else first):] and not first.startswith('26.')


def recipes(item):
    for talent in item['talents']:
        for recipe in talent.get('recipes', [talent['recipe']] if 'recipe' in talent else []):
            suffix = f'_{recipe["name"]}' if 'name' in recipe else ''
            yield f'{item["id"]}_{talent["id"]}{suffix}', recipe


def ingredient(line, item):
    return f'minecraft:{item}' if line == '26.x' else {'item': f'minecraft:{item}'}


def recipe_json(line, recipe):
    out = {'type': 'minecraft:crafting_' + ('shaped' if 'shaped' in recipe else 'shapeless'), 'category': recipe['category']}
    if 'shaped' in recipe:
        out['pattern'] = recipe['shaped']
        out['key'] = {letter: ingredient(line, item) for letter, item in recipe['key'].items()}
    else:
        out['ingredients'] = [ingredient(line, item) for item in recipe['shapeless']]
    out['result'] = {'item' if line == '1.20.1' else 'id': f'minecraft:{recipe["result"]}'}
    if recipe.get('count', 1) > 1:
        out['result']['count'] = recipe['count']
    return out


def advancement_json(line, item, recipe):
    """Puts the recipe in the recipe book once you have the item."""
    wanted = f'minecraft:{item["id"]}'
    # Minecraft 26.3 renamed this one. The 26.x jar is for both sides of that, and either ignores the name it doesn't know.
    unlocked = {'recipe': recipe, 'recipes': recipe} if line == '26.x' else {'recipe': recipe}
    return {
        'parent': 'minecraft:recipes/root',
        'criteria': {
            'has_the_item': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': [wanted] if line == '1.20.1' else wanted}]}},
            'has_the_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': unlocked},
        },
        'requirements': [['has_the_recipe', 'has_the_item']],
        'rewards': {'recipes': [recipe]},
    }


def dump(data):
    return json.dumps(data, indent='\t', ensure_ascii=False) + '\n'


def plural(count, word):
    return f'{count} {word}{"" if count == 1 else "s"}'


def since_text(item):
    return '' if since(item) == '1.20.1' else f'{since(item)}+'


def markdown():
    # The spaces keep the first column from collapsing on GitHub.
    out = []
    for group, (heading, text) in GROUPS.items():
        out += [f'### {heading}', '', text, '', f'| {"&nbsp;" * 20} | Hidden talents |', '|:---:|---|']
        for item in (i for i in ITEMS if i['group'] == group):
            badge = f'<br><sub>Minecraft {since_text(item)}</sub>' if since_text(item) else ''
            talents = '<br>'.join(f'**{title(t)}.** {t["text"]}' for t in item['talents'])
            out.append(f'| <img src="branding/items/{item["id"]}.gif" alt="" width="64"><br>**{name(item)}**{badge} | {talents} |')
        out.append('')
    return '\n'.join(out).rstrip()


def webpage():
    out = []
    for group, (heading, text) in GROUPS.items():
        out += [f'<h3>{html.escape(heading)}</h3>', f'<p>{html.escape(text)}</p>', '<table>', '<tbody>']
        for item in (i for i in ITEMS if i['group'] == group):
            badge = f'<br>Minecraft {since_text(item)}' if since_text(item) else ''
            talents = '<br>'.join(f'<strong>{html.escape(title(t))}.</strong> {html.escape(t["text"], quote=False)}' for t in item['talents'])
            out.append(f'<tr><td style="text-align: center; width: 112px;"><img src="{RAW}/items/{item["id"]}.gif" alt="" width="64"><br>'
                       f'<strong>{html.escape(name(item), quote=False)}</strong>{badge}</td><td>{talents}</td></tr>')
        out += ['</tbody>', '</table>']
    return '\n'.join(out)


def files():
    """Path to text, for everything there is to write."""
    out = {}
    for line in LINES:
        data = ROOT / 'versions' / line / 'common/resources/data/hiddentalents'
        for item in ITEMS:
            if not in_line(item, line):
                continue
            for path, recipe in recipes(item):
                out[data / 'recipe' / f'{path}.json'] = dump(recipe_json(line, recipe))
                out[data / 'advancement/recipes' / f'{path}.json'] = dump(advancement_json(line, item, f'hiddentalents:{path}'))

    lang_file = RESOURCES / 'assets/hiddentalents/lang/en_us.json'
    messages = {k: v for k, v in json.loads(lang_file.read_text()).items() if k.startswith('message.')} if lang_file.exists() else {}
    # Messages in the code carry their English text with them. Collect those, so that they can be translated.
    for source in sorted((ROOT / 'common/src/main/java').rglob('*.java')):
        for key, text in re.findall(r'\b(?:say|show)\(\s*"([a-z_.]+)",\s*"((?:[^"\\]|\\.)*)"', source.read_text()):
            messages['message.hiddentalents.' + key] = json.loads(f'"{text}"')
    messages['message.hiddentalents.seconds'] = '%s s'
    for direction in ('north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'):
        messages['message.hiddentalents.direction.' + direction.replace('-', '_')] = direction
    out[lang_file] = dump({
        'tooltip.hiddentalents.more': 'Hidden talents: hold Shift',
        'tooltip.hiddentalents.title': 'Hidden talents:',
        **{f'tooltip.hiddentalents.how.{how}': text for how, text in SHORT_HOW.items()},
        **{f'talent.hiddentalents.{i["id"]}.{t["id"]}': t['hint'] for i in ITEMS for t in i['talents']},
        **dict(sorted(messages.items())),
    })
    out[RESOURCES / 'hiddentalents_tooltips.txt'] = ''.join(f'{i["id"]} {t["id"]} {t["how"]}\n' for i in ITEMS for t in i['talents'])

    for path, make in ((ROOT / 'README.md', markdown), (ROOT / 'docs/curseforge.html', webpage)):
        if path.exists():
            out[path] = re.sub(r'(<!-- talents -->\n).*?(<!-- /talents -->)', lambda m: f'{m[1]}{make()}\n{m[2]}', path.read_text(), flags=re.S)
    return out


def main():
    check = '--check' in sys.argv
    wanted = files()
    made = [p for line in LINES for p in (ROOT / 'versions' / line / 'common/resources/data/hiddentalents').rglob('*.json')]
    stale = [p for p in made if p not in wanted]
    changed = [p for p, text in wanted.items() if not p.exists() or p.read_text() != text]
    for path in sorted(changed + stale):
        print(path.relative_to(ROOT))
    if check:
        if changed or stale:
            raise SystemExit('Out of date. Run python3 scripts/generate.py')
        return
    for path in stale:
        path.unlink()
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(wanted[path])
    print(f'{plural(len(changed), "file")} written, {plural(len(ITEMS), "item")}, {plural(sum(len(i["talents"]) for i in ITEMS), "talent")}')


if __name__ == '__main__':
    main()

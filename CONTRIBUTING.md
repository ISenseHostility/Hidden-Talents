# Contributing

Bugs and ideas go to the [issue tracker](https://github.com/ISenseHostility/Hidden-Talents/issues), where there's a form for each. The rest of this page is for when you want to change the mod yourself.

## What makes a good talent

- The item is one that is easy to forget, and already in Minecraft. The mod adds no items, blocks or mobs of its own, so that you can take it out of a world without losing anything.
- You could have guessed it. A shell has air in it. A dead bush burns.
- What the item could do before, it can still do.
- It's no use against other players, what they're riding, pets or bosses.

## Getting started

The README says [what you need to build the mod](README.md#building-from-source). To play one of the versions while you work on it:

```bash
./gradlew :neoforge-1.21.1:runClient
```

The other names are made the same way, from the loader and the Minecraft line, such as `:fabric-26.x`. [`targets.json`](targets.json) has all eight.

## Adding or changing a talent

1. **Describe it in [`talents.json`](talents.json).** `hint` is the line in the tooltip, `text` is what the tables in the README and on CurseForge say, and `how` is one of the words in `HOW` in [`scripts/generate.py`](scripts/generate.py). A talent that is a recipe has the recipe in here too, and needs no code.
2. **Run `python3 scripts/generate.py`.** It writes the recipes, the language file and the tables. Don't edit those by hand.
3. **Write what it does.** The code is in [`common/src/main/java`](common/src/main/java/io/github/isensehostility/hiddentalents), in the class whose name fits the item, such as `SeaTalents`. `Talent` explains the triggers and conditions, and `Act` has what talents need all the time: messages, sounds, effects, and finding the mobs nearby. For talents that hurt or bother a mob, `isTarget` and `targetsAround` already leave out pets, bosses and what players are riding.
4. **Write a test** in the class with the matching name in [`common/src/selftest/java`](common/src/selftest/java/io/github/isensehostility/hiddentalents), such as `SeaTests`. Recipes get a line in `RecipeTests`. If a talent that isn't a recipe has no test, the tests fail.

The code in `common` has to compile on every Minecraft line. If Minecraft spells something differently somewhere, add it to `Compat`, which each line has its own copy of in `versions/<minecraft>/common`.

## Testing

Build the test jars, and let the fake player try everything on a real server. The script runs on Linux and macOS. On Windows, use WSL. Running this script means that you agree to the [Minecraft EULA](https://aka.ms/MinecraftEULA) for that server. It needs the Java that the Minecraft version runs on, and looks for it in `JAVA_HOME_17_X64`, `JAVA_HOME_21_X64` or `JAVA_HOME_25_X64`, and then in `JAVA_HOME`.

```bash
./gradlew build -Pselftest
```

```bash
python3 scripts/smoke_test.py fabric 26.4.1 --only 'clock\..*'
```

Without `--only`, it tries every talent. After that it starts the server once more with the normal jar from `dist/`, so run `./gradlew build` first.

If you changed any code, also check that the 26.x jars still fit every version of that line:

```bash
python3 scripts/check_links.py
```

## Before you open a pull request

- `python3 scripts/generate.py --check` has nothing to say.
- The tests pass on at least one loader for each Minecraft line that you touched.
- The change is described in [`CHANGELOG.md`](CHANGELOG.md).

What you add is under the [MIT License](LICENSE), like the rest of the project. Only the fonts in `branding/` have [their own license](branding/src/fonts/OFL.txt).

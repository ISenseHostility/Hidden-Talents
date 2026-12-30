# Publishing to CurseForge

One workflow builds all jars, tests them, and uploads them. It only runs when you start it.

## Once

1. Create the project on CurseForge if it doesn't exist yet. Its number is on the right side of the project page, under "Project ID".
2. Make an API token at <https://legacy.curseforge.com/account/api-tokens>. Copy it right away.
3. On GitHub, go to **Settings > Secrets and variables > Actions**:
   - On the **Secrets** tab, add a repository secret `CURSEFORGE_TOKEN` with the token.
   - On the **Variables** tab, add a repository variable `CURSEFORGE_PROJECT_ID` with the number.

The links that the workflow shows expect the project at `curseforge.com/minecraft/mc-mods/hidden-talents`. If its address is different, change `PAGE` at the top of `scripts/publish.py`.

## Every release

1. Raise `mod_version` in `gradle.properties`.
2. Write what is new in `CHANGELOG.md`, under a heading with that version, such as `## 1.0.1`. That section becomes the changelog on CurseForge.
3. Push to `main`.
4. Go to **Actions > Publish to CurseForge > Run workflow** and start it as it is. **Dry run** is on, so it builds and checks everything and uploads nothing. The log of the "Upload" job shows every request it would make.
5. Start it again with **Dry run** off. The page of the run then has a table with a link to every file. CurseForge has to approve new files before the links work for everyone.

## The form

| Box | What it does |
|---|---|
| Minecraft version, Loader | Leave both on `all` to publish all eight jars. Pick one to publish only that Minecraft version or that loader. Pick both for a single jar. |
| Release type | `release`, `beta` or `alpha`. |
| What is new | Replaces the section of `CHANGELOG.md`. The box has one line, so write `\n` for a new one. |
| Dry run | On: nothing gets uploaded. |

There is no NeoForge jar for 1.20.1. The Forge jar runs on both.

## If it fails

Nothing is uploaded before all jars are built, tested and checked, and CurseForge knows all the version names.

If an upload fails after that, the log says which files are up and which aren't. Fix the problem, then choose **Re-run failed jobs** on the same run. It skips the files that are up.

Don't start a new run for everything after some files went up. A new run doesn't know about the old one, and CurseForge would get those files twice. If the fix needs a commit, start a new run for each missing jar instead.

If the connection breaks in the middle of an upload, nobody can tell whether CurseForge got the file. The workflow doesn't try that file again. Look at the project's files, and if it isn't there, start a new run for only that jar.

| Message | What to do |
|---|---|
| 401 | The token is wrong or was revoked. Make a new one and update the secret. |
| 403 or 404 | The project number is wrong, or the token belongs to someone who isn't a member of the project. |
| CurseForge does not know what is meant by 26.5 | It doesn't list that Minecraft version yet. Wait, or take it out of `targets.json` for now. |

## On your own computer

This prints every upload without doing it, and works without a token. It needs Python 3.11 or newer.

```
./gradlew build
python3 scripts/publish.py --dry-run
```

`python3 scripts/publish.py --help` lists the options. For a real upload, it reads the token and the number from the environment variables `CURSEFORGE_TOKEN` and `CURSEFORGE_PROJECT_ID`.

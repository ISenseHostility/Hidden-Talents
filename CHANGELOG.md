# Changelog

## 1.0.2

**Hands off the props.** One more fix for everyone who plays with a mod that protects land, such as Open Parties and Claims.

- Fixed: from just outside someone's claim, the recovery compass could gather the items and experience lying in it, such as the harvest of a farm, even if you can't pick them up there by hand. In Open Parties and Claims, that worked if the owner had switched off "Protect Item Use in Neighbors".
- What lies on land where you can't change anything now stays there. The rest still comes to you. If there is nothing else within reach, you read "This land is protected" above your hotbar, and the compass needs no rest.
- In multiplayer, it is the server that decides this, so that is where this update matters.

## 1.0.1

**Good neighbors.** For everyone who plays with a mod that protects land, such as Open Parties and Claims.

- Fixed: from just outside someone's claim, you could poison their animals, villagers and golems with a poisonous potato's stink trap, and throw them into the air with a heavy core's slam (Minecraft 1.21.1 and newer).
- Every talent that reaches further than your click now asks the mod that protects the land first. That goes for mobs, and also for blocks, such as the corner of a field that a pitcher plant waters. Mobs you may fight there by hand, like monsters in most claims, are still fair game.
- If you click on a block or a mob that is off limits because of that, you read "This land is protected" above your hotbar.

## 1.0.0

**First release.** For Minecraft 1.20.1, 1.21.1 and 26.1 to 26.4.1, on Fabric, Forge and NeoForge.

- 28 forgotten items get 90 new uses in total. The [README](README.md#the-talents) lists them all.
- Hold Shift over an item to see its talents.
- Every talent that isn't a recipe can be switched off in `config/hiddentalents.properties`. Recipes can be removed with a data pack.
- The mobs in the entity type tag `hiddentalents:unimpressed` are left alone: the ender dragon, elder guardian, warden and wither, unless a data pack changes it.
- Chiseled soulshale and ice crystal need Minecraft 26.4, heavy core and armadillo scute need 1.21.1.

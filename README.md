<div align="center">

<img src="branding/banner.gif" alt="Hidden Talents: forgotten items step out from behind red velvet curtains into the spotlight" width="100%">

**A Minecraft mod that gives the items you never use something to do.**

<a href="https://fabricmc.net/use/"><img src="branding/badges/fabric.gif" alt="Runs on Fabric" height="40"></a>
<a href="https://files.minecraftforge.net/"><img src="branding/badges/forge.gif" alt="Runs on Forge" height="40"></a>
<a href="https://neoforged.net/"><img src="branding/badges/neoforge.gif" alt="Runs on NeoForge" height="40"></a>
<br>
<a href="#supported-versions"><img src="branding/badges/minecraft-lts.gif" alt="Minecraft LTS: 1.20.1, 1.21.1 and 26.x" height="40"></a>
<a href="https://www.curseforge.com/minecraft/mc-mods/hidden-talents"><img src="branding/badges/curseforge.gif" alt="Download on CurseForge" height="40"></a>

[![Needed on the server and on every client](https://img.shields.io/badge/Needed%20on-Server%20%2B%20clients-b3243b?style=for-the-badge&labelColor=3a0d18)](#installation)
[![License: MIT](https://img.shields.io/badge/License-MIT-b0713a?style=for-the-badge&labelColor=3a0d18)](LICENSE)

[About](#about)&nbsp;· [How&nbsp;it&nbsp;works](#how-it-works)&nbsp;· [The&nbsp;talents](#the-talents)&nbsp;· [Installation](#installation)&nbsp;· [Supported&nbsp;versions](#supported-versions)&nbsp;· [Settings](#settings)&nbsp;· [FAQ](#faq)&nbsp;· [Building](#building-from-source)&nbsp;· [Support](#support)

</div>

<a name="about"></a>
<img src="branding/headers/about.gif" alt="About" width="100%">

A poisonous potato is a bad lunch. The fletching table is a desk for a villager. The dragon egg sits on a shelf and gathers dust. Items like these have been waiting in the wings for years, and **Hidden Talents** gives 28 of them a turn on stage.

Each item gets three or four new uses that suit it, **90 in total**. A nautilus shell has air in it, so you can breathe from it. A clock can stop time, but only for a moment. **The mod adds no items, blocks or mobs of its own**, so there is nothing new to find, and everything these items did before, they still do.

### Tonight's line-up

<img src="branding/scenes/stop-time.gif" alt="A clock stops, and the zombie and the skeleton around the player freeze in mid-step" width="400" align="right" vspace="6">
<h3>The&nbsp;clock stops&nbsp;time</h3>
Sneak and right-click, and every mob within 8 blocks stands still for 5 seconds. That's enough to walk away with your dignity.<br clear="right"><br>
<img src="branding/scenes/dragon-roar.gif" alt="A dragon egg roars, and the monsters around it glow and cower" width="400" align="right" vspace="6">
<h3>The&nbsp;dragon egg&nbsp;roars</h3>
Put it down, sneak, and right-click it with an empty hand. Monsters within 24 blocks glow and are weakened for 20 seconds. The egg also fills bottles with dragon's breath, and it pulls you out of the void.<br clear="right"><br>
<img src="branding/scenes/stink-trap.gif" alt="A green cloud rises from a mashed potato. A raider who runs through it is poisoned, and the player only makes a face" width="400" align="right" vspace="6">
<h3>The&nbsp;potato takes&nbsp;revenge</h3>
Mash a poisonous potato into the ground, and for 15 seconds a cloud hangs there that poisons the mobs in it. Players only wrinkle their noses, and so do spiders and the undead, because those can't be poisoned.<br clear="right"><br>
<img src="branding/scenes/phantom-parachute.gif" alt="A falling player unfolds a phantom membrane and floats down" width="400" align="right" vspace="6">
<h3>The&nbsp;phantom catches&nbsp;you</h3>
Right-click with a phantom membrane while you're falling, and it opens like a parachute: 10 seconds of Slow Falling.<br clear="right"><br>
<img src="branding/scenes/fletching.gif" alt="A hand puts flint, a stick and a feather on a fletching table and gets six arrows, and a potion tips them" width="400" align="right" vspace="6">
<h3>The&nbsp;fletching table finds&nbsp;work</h3>
With flint, a stick and a feather it makes 6 arrows instead of 4. With a potion it tips up to 16. With glowstone dust it makes spectral arrows, and with a piece of string it repairs a worn bow.<br clear="right"><br>

**Also on the bill:** a heart of the sea that calls the rain, a nether star that charges a respawn anchor, an echo shard that takes you back to where you died, a spyglass that reads the weather forecast, and a dead bush that a goat will trade its horn for. [The whole program](#the-talents) is below.

<a name="how-it-works"></a>
<img src="branding/headers/how-it-works.gif" alt="How it works" width="100%">

<p><img src="branding/how-it-works.gif" alt="1: hold Shift over a torchflower to read its talents. 2: right-click a zombie with it, and the zombie burns. 3: take a bow" width="100%"></p>

Point at one of the 28 items in your inventory and hold **Shift**. The tooltip lists its talents, and the yellow words in front of each one say what to do:

| The tooltip says | What you do |
| --- | --- |
| **Right&#8209;click** | Hold the item in your main hand and right-click what comes next in the line: the air, a block or a mob |
| **Sneak&nbsp;+ right&#8209;click** | The same, while you sneak |
| **Right&#8209;click&nbsp;it** | Put the block or the minecart down, then right-click it with what the line names |
| **Off&nbsp;hand** | Keep the item in your off hand. It works for as long as it's there |
| **Carry it** | Have it anywhere in your inventory |
| **Look** | Look through the spyglass |
| **Craft** | It's a recipe. You find it in your recipe book once you have the item |

**House rules**

- **Clicks only count from your main hand.** An item in your off hand never goes off by accident.
- **No tricks on the audience.** Talents don't work against other players, what they're riding, or anyone's pets. You can groom your own with a brush, and it likes that.
- **Bosses are unimpressed.** The ender dragon, elder guardian, warden and wither can't be hurt, held or moved this way. Wardens do have a weak spot for the soulshale's lullaby. Data packs [can change](#settings) who is on this list.
- **Someone else's land is someone else's stage.** If a mod protects it, talents don't change its blocks, bother its mobs or take what's lying around, not even from across the border.
- **Some acts need a rest.** If a talent isn't ready yet, you read above your hotbar how long it still takes.

<a name="the-talents"></a>
<img src="branding/headers/talents.gif" alt="The talents" width="100%">

Here is everyone, in order of appearance: the [forgotten](#forgotten), the [one-trick ponies](#one-trick-ponies), the [understudies](#understudies) and the [sniffer finds](#sniffer-finds). If there is a version under an item's name, older versions of Minecraft don't have that item.

<!-- talents -->
### Forgotten

Items that had no real use at all.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Hidden talents |
|:---:|---|
| <img src="branding/items/poisonous_potato.gif" alt="" width="64"><br>**Poisonous Potato** | **Compost.** Goes in a composter, with an 85% chance to add a layer.<br>**Plant.** Can be planted on farmland. It grows into an ordinary potato plant.<br>**Stink trap.** Sneak and right-click the ground to mash it into a cloud: for 15 seconds, it poisons the mobs that walk through. Players only wrinkle their noses, like spiders and the undead. Every 3 seconds.<br>**Ferment.** Craft it with sugar and a brown mushroom for a fermented spider eye, no spider needed. |
| <img src="branding/items/fletching_table.gif" alt="" width="64"><br>**Fletching Table** | **Carve.** Right-click it with flint while carrying a stick and a feather: you get 6 arrows instead of 4.<br>**Tip.** Right-click it with a drinkable potion to tip up to 16 arrows you carry. No dragon's breath needed, and you keep the bottle.<br>**Spectral.** Right-click it with one glowstone dust to turn 2 arrows you carry into spectral arrows.<br>**Restring.** Right-click it with a worn bow, crossbow or fishing rod: one string from your inventory restores a quarter of its durability. |
| <img src="branding/items/dragon_egg.gif" alt="" width="64"><br>**Dragon Egg** | **Breath.** Right-click the placed egg with a glass bottle to fill it with dragon's breath, once every 60 seconds.<br>**Roar.** Sneak and right-click the placed egg with an empty hand. It roars: monsters within 24 blocks glow and are weakened for 20 seconds. Once a minute.<br>**Void rescue.** Fall into the void with the egg in your inventory and it takes you back to where you last stood. You keep the egg. It needs 10 minutes of rest afterwards. |
| <img src="branding/items/dead_bush.gif" alt="" width="64"><br>**Dead Bush** | **Compost.** Goes in a composter, with a 50% chance to add a layer.<br>**Kindling.** Right-click an unlit campfire to light it, or a burning one to turn its smoke into a tall signal.<br>**Goat snack.** Feed it to an adult goat and it drops one of its horns, without any ramming. A goat only has two.<br>**Brown dye.** Crafts into brown dye, no jungle needed. |
| <img src="branding/items/sculk_vein.gif" alt="" width="64"><br>**Sculk Vein** | **Hush.** Right-click a natural sculk shrieker to gag it. It still shrieks, but it never summons a warden again.<br>**Snare.** Right-click a mob to tangle it up: it can barely move for 6 seconds.<br>**Regrow.** Four veins craft into a block of sculk. |
| <img src="branding/items/chiseled_soulshale.gif" alt="" width="64"><br>**Chiseled Soulshale**<br><sub>Minecraft 26.4+</sub> | **Hymn.** Right-click the placed block with an empty hand and the singer sings: players within 12 blocks get Regeneration II for 10 seconds. Once a minute.<br>**Lullaby.** Sneak and right-click it with an empty hand to make every warden within 32 blocks forget who it was angry at. Once a minute.<br>**Bottle voice.** Right-click it with a glass bottle to sing 12 of your experience points into a bottle o' enchanting. |
| <img src="branding/items/ice_crystal.gif" alt="" width="64"><br>**Ice Crystal**<br><sub>Minecraft 26.4+</sub> | **Freeze water.** Right-click water to freeze the surface around that spot, 5 blocks across.<br>**Freeze lava.** Right-click a lava source to turn it into obsidian.<br>**Chill.** Right-click a mob to freeze it: it's slowed and takes frost damage for about 8 seconds. The undead don't feel the cold, and villagers and saddled mounts are spared.<br>**Douse.** Sneak and right-click the air to put yourself out, along with any fire within 4 blocks. |
| <img src="branding/items/furnace_minecart.gif" alt="" width="64"><br>**Minecart with Furnace** | **Smelt.** Right-click the placed minecart with anything a furnace can smelt, except tools and armor: it smelts up to 8 at once for one coal or charcoal you carry.<br>**Coal block.** Now takes blocks of coal: as many of the nine pieces as fit go in at once, and you get the rest back.<br>**Whistle.** Sneak and right-click it with an empty hand to blow the whistle: mobs within 8 blocks are pushed away from it. Every 3 seconds. |

### One-trick ponies

Items that were only ever good for one thing.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Hidden talents |
|:---:|---|
| <img src="branding/items/nautilus_shell.gif" alt="" width="64"><br>**Nautilus Shell** | **Deep breath.** Right-click to breathe from the shell: 45 seconds of Water Breathing. The shell stays, and needs 2 minutes to fill up again.<br>**Pocket sea.** Right-click an empty cauldron to pour the sea out of the shell and fill it with water, even in the Nether. The shell stays.<br>**Dolphin gift.** Give it to a dolphin for 3 minutes of Dolphin's Grace. |
| <img src="branding/items/heart_of_the_sea.gif" alt="" width="64"><br>**Heart of the Sea** | **Call rain.** Right-click under the open sky to call the rain, or to send it away. Once every 10 minutes.<br>**Sea blood.** Hold it in your off hand in water for Conduit Power, without a conduit.<br>**Sea sense.** Sneak and right-click to feel how far away the nearest ocean monument is, and in which direction. |
| <img src="branding/items/echo_shard.gif" alt="" width="64"><br>**Echo Shard** | **Sonar.** Right-click for a sonar ping: every mob within 24 blocks glows through walls for 6 seconds. The shard stays. Every 10 seconds.<br>**Echo step.** Sneak and right-click to return to where you last died, or to the nearest safe spot within 8 blocks of it, if it is in this dimension. Uses up the shard.<br>**Awaken.** Right-click a sculk shrieker you placed yourself to wake it up, so that it can summon a warden like a natural one. |
| <img src="branding/items/disc_fragment_5.gif" alt="" width="64"><br>**Disc Fragment** | **Scratch.** Right-click to scratch it. The noise makes monsters within 12 blocks forget their target for 5 seconds. The fragment stays. Every 20 seconds.<br>**Press copy.** Right-click a jukebox that has a disc in it to press a copy of that disc. Every 3 seconds.<br>**Creeper deal.** Hand it to a creeper. It leaves in a puff of smoke and you get one of the discs creepers drop, no skeleton needed. |
| <img src="branding/items/prismarine_crystals.gif" alt="" width="64"><br>**Prismarine Crystals** | **Revive coral.** Right-click dead coral of any shape to bring it back to life. This only works in water or right next to it.<br>**Sea eyes.** Right-click under water to crush one into your eyes: 90 seconds of Night Vision.<br>**Sea pickle.** Craft it with kelp for 2 sea pickles. |
| <img src="branding/items/heavy_core.gif" alt="" width="64"><br>**Heavy Core**<br><sub>Minecraft 1.21.1+</sub> | **Slam.** Sneak and right-click the ground to slam it down: mobs within 5 blocks take 6 damage and are thrown into the air. Every 8 seconds.<br>**Anchor.** Hold it in your off hand, and neither hits nor explosions knock you back. Only the wings of the ender dragon and the roar of a ravager still do.<br>**Smith.** Right-click a chipped or damaged anvil to repair it by one step. Once every 5 minutes. |
| <img src="branding/items/nether_star.gif" alt="" width="64"><br>**Nether Star** | **Starlight.** Right-click for a flash of starlight: undead mobs within 16 blocks catch fire for 8 seconds. Every 45 seconds.<br>**Recharge.** Right-click a respawn anchor to charge it fully. The star stays. Once every 10 minutes.<br>**Wither ward.** Hold it in your off hand and the Wither effect wears off right away. |
| <img src="branding/items/shulker_shell.gif" alt="" width="64"><br>**Shulker Shell** | **Float.** Right-click to float upwards for 3 seconds and then drift down safely. The shell stays, and rests for 30 seconds.<br>**Uplift.** Right-click a mob to make it levitate for 5 seconds. The shell stays, and rests for as long.<br>**Shell up.** Hold it in your off hand and sneak to hide behind it: Resistance II for as long as you stay down. |
| <img src="branding/items/dragon_breath.gif" alt="" width="64"><br>**Dragon's Breath** | **Exhale.** Right-click to breathe out a cloud in front of you, one at a time. It hurts every mob in it for 6 seconds. You keep the bottle.<br>**Chorus youth.** Right-click a chorus flower that has stopped growing to make it young again. You keep the bottle.<br>**End stone.** Craft it with 8 cobblestone for 8 end stone. |
| <img src="branding/items/recovery_compass.gif" alt="" width="64"><br>**Recovery Compass** | **Last words.** Right-click to read the exact place where you last died, in any dimension.<br>**Gather.** Sneak and right-click to pull every dropped item and experience orb within 16 blocks to you, except what is closer to another player. Every 20 seconds.<br>**Second chance.** Hold it in your off hand within 32 blocks of where you last died for Speed II and Resistance I. |
| <img src="branding/items/spyglass.gif" alt="" width="64"><br>**Spyglass** | **Spotter.** Look at a mob up to 96 blocks away: it glows for 10 seconds, and you see its health and distance. Pets and bosses don't glow.<br>**Rangefinder.** Look at a block to see how far away it is, up to 256 blocks.<br>**Forecast.** Look up at the open sky to read when the weather is going to change. |

### Understudies

Items with a use or two that rarely came up.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Hidden talents |
|:---:|---|
| <img src="branding/items/rabbit_hide.gif" alt="" width="64"><br>**Rabbit Hide** | **Hare steps.** Right-click to wrap your feet in it: 20 seconds of Jump Boost II and Speed I.<br>**Patch.** Sneak and right-click to patch the most worn piece of leather armor you're wearing, by 25 durability.<br>**Bundle.** Six hides and two pieces of string make a bundle.<br>**Bookbinding.** Binds a book, just like leather does. |
| <img src="branding/items/phantom_membrane.gif" alt="" width="64"><br>**Phantom Membrane** | **Parachute.** Right-click while you're falling to unfold it as a parachute: 10 seconds of Slow Falling.<br>**Sleepless.** Sneak and right-click to feel as if you just slept, so phantoms stay away for another three days.<br>**Dim glass.** Four membranes around a block of glass make 2 tinted glass, no amethyst needed. |
| <img src="branding/items/glow_ink_sac.gif" alt="" width="64"><br>**Glow Ink Sac** | **Splat.** Right-click a mob to splash it with ink: it glows for a minute.<br>**Paint.** Right-click the side of a solid block to paint a patch of glow lichen on it.<br>**Ink cloud.** Sneak and right-click to squirt a cloud of ink: monsters within 6 blocks lose sight of you, and you're invisible for 6 seconds.<br>**Spectral.** Eight arrows around an ink sac make 8 spectral arrows. |
| <img src="branding/items/armadillo_scute.gif" alt="" width="64"><br>**Armadillo Scute**<br><sub>Minecraft 1.21.1+</sub> | **Curl up.** Right-click to curl up like an armadillo: Resistance IV for 5 seconds, but you can hardly move. The scute stays, and rests for 40 seconds.<br>**Armor plate.** Sneak and right-click to repair the most worn piece of armor you're wearing by 50 durability, whatever it's made of.<br>**Chainmail.** Together with iron nuggets it makes chainmail armor, one scute in the middle of each piece. |
| <img src="branding/items/clock.gif" alt="" width="64"><br>**Clock** | **Almanac.** Right-click for the day, the exact time and how long you have until monsters come out, or until morning.<br>**Hurry.** Right-click a crop, sapling or other growing plant to make time fly for it. Every 30 seconds.<br>**Stop time.** Sneak and right-click to stop the clock for every mob within 8 blocks: they stand still for 5 seconds. Once a minute. |
| <img src="branding/items/brush.gif" alt="" width="64"><br>**Brush** | **Clean.** Right-click mossy cobblestone or mossy stone bricks of any shape to brush them clean. The moss comes off as a moss carpet.<br>**Sift.** Right-click gravel to sift it: you always get a flint, and sand is left behind.<br>**Groom.** Right-click your own pet to groom it: it heals 4 hearts. Cats leave a piece of string behind. Every 30 seconds. |
| <img src="branding/items/popped_chorus_fruit.gif" alt="" width="64"><br>**Popped Chorus Fruit** | **Blink.** Right-click to blink up to 8 blocks in the direction you're looking. Unlike the raw fruit, you decide where to.<br>**Scatter.** Right-click a mob to send it somewhere random within 16 blocks.<br>**Pearl.** Four of them around an emerald make an ender pearl. |

### Sniffer finds

All that digging, for a flower.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Hidden talents |
|:---:|---|
| <img src="branding/items/torchflower.gif" alt="" width="64"><br>**Torchflower** | **Bright eyes.** Hold it in your off hand for Night Vision.<br>**Ignite.** Right-click a mob to set it on fire for 8 seconds. Villagers, saddled mounts and anyone who'd rather have the flower are spared.<br>**Torches.** Craft it with a stick for 8 torches. It's in the name. |
| <img src="branding/items/pitcher_plant.gif" alt="" width="64"><br>**Pitcher Plant** | **Sip.** Right-click to drink from it: it heals 3 hearts and washes away harmful effects.<br>**Watering can.** Right-click farmland or a crop to water the field, 7 blocks across, and help the crops along. The plant stays. Every 30 seconds.<br>**Bug trap.** Right-click a silverfish, endermite or cave spider: the plant swallows it whole and leaves you 2 slimeballs. |
<!-- /talents -->

<a name="installation"></a>
<img src="branding/headers/installation.gif" alt="Installation" width="100%">

1. Install [Fabric](https://fabricmc.net/use/), [Forge](https://files.minecraftforge.net/) or [NeoForge](https://neoforged.net/) for one of the [supported versions](#supported-versions).
2. Download Hidden Talents for that version and loader from [CurseForge](https://www.curseforge.com/minecraft/mc-mods/hidden-talents). On Fabric, also get [**Fabric API**](https://www.curseforge.com/minecraft/mc-mods/fabric-api).
3. Put the files in your `mods` folder.
4. Playing multiplayer? Install it on the server and on every client.

<a name="supported-versions"></a>
<img src="branding/headers/versions.gif" alt="Supported versions" width="100%">

| Minecraft | Fabric | Forge | NeoForge |
| --- | :---: | :---: | :---: |
| **26.x** <img src="https://img.shields.io/badge/LTS-f2b63d?style=flat-square" alt="LTS"><br><sub>Java 25</sub> | Yes | Yes | Yes |
| **1.21.1** <img src="https://img.shields.io/badge/LTS-f2b63d?style=flat-square" alt="LTS"><br><sub>Java 21</sub> | Yes | Yes | Yes |
| **1.20.1** <img src="https://img.shields.io/badge/LTS-f2b63d?style=flat-square" alt="LTS"><br><sub>Java 17</sub> | Yes | Yes | Yes, with the Forge file |

**26.x** stands for 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4 and 26.4.1. They share one file per loader.

**LTS** means long-term support: Hidden Talents keeps getting updates for all three, on every loader.

The name of a file says what it is for. `hidden-talents-fabric-26.x-1.0.2.jar` is version 1.0.2 of the mod, for Fabric on Minecraft 26.x.

Older versions of Minecraft don't have every item yet, so the cast gets smaller:

| Minecraft | Items | Talents | Not there yet |
| --- | :---: | :---: | --- |
| 26.4, 26.4.1 | 28 | 90 | Everyone is here |
| 26.1 to 26.3, 1.21.1 | 26 | 83 | Chiseled soulshale, ice crystal |
| 1.20.1 | 24 | 77 | Chiseled soulshale, ice crystal, heavy core, armadillo scute |

<a name="settings"></a>
<img src="branding/headers/settings.gif" alt="Settings" width="100%">

**Switch a talent off:** the first time you start the game with the mod, it writes `config/hiddentalents.properties`, with a line for every talent that isn't a recipe. Set one to `false` and restart.

```properties
clock.stop_time=false
```

On a server, the server's file counts. The tooltip keeps listing the talent.

**Remove a recipe:** use a data pack, the way you would for any other recipe. The names are made of the item and the talent, such as `torchflower_torches`. This goes in the data pack's `pack.mcmeta`, next to `pack`:

```json
"filter": {
  "block": [
    { "namespace": "hiddentalents", "path": "torchflower_torches" }
  ]
}
```

**Pick who is unimpressed:** talents leave the mobs in the entity type tag `hiddentalents:unimpressed` alone. Add your own in a data pack, in `data/hiddentalents/tags/entity_type/unimpressed.json` (the folder is called `entity_types` on 1.20.1):

```json
{
  "values": [ "minecraft:iron_golem" ]
}
```

That adds iron golems to the bosses. Put `"replace": true` in there as well, and your list takes the place of the one with the bosses.

<a name="faq"></a>
<img src="branding/headers/faq.gif" alt="FAQ" width="100%">

**I click and nothing happens?**<br>
Check that the item is in your main hand, and whether the talent wants you to sneak. If that's not it, the talent may be switched off on the server.

**Can other players use talents against me?**<br>
No, they only work on mobs, and they leave everyone's pets and mounts alone.

**Does it respect claimed land?**<br>
Yes. Talents ask the mod that protects the land, and what you can't do there by hand, they can't either. That's tested with [Open Parties and Claims](https://www.curseforge.com/minecraft/mc-mods/open-parties-and-claims).

**Can I add it to a world I already have, and take it out again?**<br>
Yes, both. The items you have get their talents right away, and nothing goes missing from your world without the mod.

**Can I use it in a modpack?**<br>
Yes. It's under the MIT license, and you can [switch off](#settings) what doesn't fit.

<a name="building-from-source"></a>
<img src="branding/headers/building.gif" alt="Building from source" width="100%">

Gradle needs Java 25 to start. It uses Java 17 and 21 for the older versions, and downloads those itself if you don't have them.

```bash
git clone https://github.com/ISenseHostility/Hidden-Talents.git
cd Hidden-Talents
./gradlew build
```

That builds all eight jars and puts them in `dist/`. To build just one, use its name, which is the loader and the Minecraft line:

```bash
./gradlew :fabric-1.21.1:build
```

**Project layout**

| Path | What's in it |
| --- | --- |
| [`talents.json`](talents.json) | Every item, its talents and its recipes. The tooltips, the recipe files and the tables on this page are made from it |
| [`common/`](common) | The mod itself, shared by every jar |
| [`versions/`](versions) | For each Minecraft line, what is different there, and an entry point for each loader |
| [`targets.json`](targets.json) | Which jar runs on what |
| [`scripts/`](scripts) | For writing the files that are made from `talents.json`, testing the jars and publishing them |
| [`docs/`](docs) | The text of the CurseForge page, and [how to publish](docs/publishing.md) |
| [`branding/`](branding) | The pixel art on this page, and the code that draws it |

Want to add a talent or fix one? [CONTRIBUTING.md](CONTRIBUTING.md) goes through it step by step, tests included.

<a name="support"></a>
<img src="branding/headers/support.gif" alt="Support" width="100%">

Bugs, crashes and ideas for new acts go to the [issue tracker](https://github.com/ISenseHostility/Hidden-Talents/issues). Please say which Minecraft version and mod loader you use, and add the log if the game crashed. What changed in each version is in the [changelog](CHANGELOG.md).

### License

Hidden Talents is © 2026 ISenseHostility and released under the [MIT License](LICENSE). The fonts in `branding/` have [their own license](branding/src/fonts/OFL.txt). It is not an official Minecraft product, and not approved by or associated with Mojang or Microsoft.

<img src="branding/footer.gif" alt="The curtain falls" width="100%">

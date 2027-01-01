package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.Vec3;

final class FieldTests {
	private FieldTests() {
	}

	static void register() {
		spyglass();
		clock();
		iceCrystal();
		torchflower();
		pitcherPlant();
	}

	// ---- spyglass

	private static void spyglass() {
		test("spyglass.spotter", stage -> {
			Mob husk = stage.summon("husk", 0, 0, 7);
			husk.setHealth(12.5F);
			stage.hold("spyglass", 1);
			stage.passive();
			stage.check("nothing happens until it's raised", !Compat.hasEffect(husk, "glowing"));
			stage.use();

			stage.set(stage.at(0, 1, 4), "stone");
			stage.passive();
			stage.check("not through walls", !Compat.hasEffect(husk, "glowing"));
			stage.equal("message in front of a wall", "Stone: 4 blocks away", stage.message());

			stage.set(stage.at(0, 1, 4), "glass");
			stage.passive();
			stage.check("but through windows", Compat.hasEffect(husk, "glowing"));
			stage.equal("message", "Husk: 13 of 20 health, 7 blocks away", stage.message());
			stage.player.stopUsingItem();
		}).after(195, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check("it glows for 10 seconds", Compat.hasEffect(mob, "glowing"));
			}
		}).after(10, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check("and not longer", !Compat.hasEffect(mob, "glowing"));
			}
		});

		test("spyglass.spotter", stage -> {
			stage.hold("spyglass", 1);
			stage.use();
			Mob guardian = stage.summon("elder_guardian", 0, 0, 7);
			stage.passive();
			stage.check("bosses don't glow", !Compat.hasEffect(guardian, "glowing"));
			stage.equal("message for a boss", "Elder Guardian: 80 of 80 health, 7 blocks away", stage.message());
			Mob wolf = pet(stage, "wolf", 0, 0, 5);
			stage.look(0, 14);
			stage.passive();
			stage.check("pets don't glow", !Compat.hasEffect(wolf, "glowing"));
			stage.check("message for a pet", stage.message().startsWith("Wolf: ") && stage.message().endsWith(" health, 5 blocks away"));

			wolf.discard();
			stage.summon("husk", 0, 0, 1);
			stage.look(0, 0);
			stage.passive();
			stage.equal("message right in front of one", "Husk: 20 of 20 health, 1 block away", stage.message());

			// Straight down, next to the stage.
			stage.player.setPos(stage.middle(12, 0, 0).subtract(0, 0.5, 0));
			stage.look(0, 90);
			Mob near = stage.summon("husk", 12, -94, 0);
			stage.passive();
			stage.check("94 blocks away", Compat.hasEffect(near, "glowing"));
			stage.equal("message", "Husk: 20 of 20 health, 94 blocks away", stage.message());
			near.discard();
			Mob far = stage.summon("husk", 12, -100, 0);
			stage.passive();
			stage.check("100 blocks are too far", !Compat.hasEffect(far, "glowing"));
			far.discard();
		});

		test("spyglass.spotter", stage -> {
			stage.hold("spyglass", 1);
			stage.use();
			BlockPos door = stage.at(0, 0, 4);
			stage.set(door, "iron_door");
			stage.set(door.above(), Compat.block("iron_door").defaultBlockState().setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER));
			// As close behind the door as it can get.
			Mob husk = stage.summon("husk", 0, 0, 5);
			husk.setPos(Vec3.atBottomCenterOf(door).add(0, 0, 0.81));
			stage.passive();
			stage.check("not through the door it leans on", !Compat.hasEffect(husk, "glowing"));
			stage.equal("message", "Iron Door: 4 blocks away", stage.message());
			stage.set(door.above(), "air");
			stage.set(door, "air");
			stage.set(stage.at(0, 1, 3), "barrier");
			stage.passive();
			stage.check("but through a barrier", Compat.hasEffect(husk, "glowing"));
		});

		test("spyglass.rangefinder", stage -> {
			stage.hold("spyglass", 1);
			stage.use();
			stage.player.setPos(stage.middle(0, 0, 0).subtract(0, 0.5, 0.5));
			stage.set(stage.at(0, 1, 6), "gold_block");
			stage.passive();
			stage.equal("message", "Block of Gold: 6 blocks away", stage.message());
			stage.set(stage.at(0, 1, 1), "gold_block");
			stage.passive();
			stage.equal("up close", "Block of Gold: 1 block away", stage.message());

			stage.player.setPos(stage.middle(12, 0, 0).subtract(0, 0.5, 0));
			stage.look(0, 90);
			Act.lastMessage = "";
			stage.passive();
			stage.equal("the ground is more than 256 blocks away", "", stage.message());
			BlockPos below = stage.at(12, -100, 0);
			stage.set(below, "water");
			stage.passive();
			stage.equal("over water", "Water: 101 blocks away", stage.message());
			stage.set(below, "air");
		});

		test("spyglass.rangefinder", stage -> {
			stage.hold("spyglass", 1);
			stage.use();
			stage.passive();
			stage.equal("where the loaded world ends", "", stage.message());
			stage.check("looking there didn't load any more of it", stage.level.getChunkSource().getChunkNow(0, 15) == null);
		});

		test("spyglass.forecast", stage -> {
			stage.hold("spyglass", 1);
			stage.use();
			stage.look(0, -45);
			stage.passive();
			stage.equal("in the sun", "Rain in 10 min", stage.message());
			Compat.setRain(stage.level, true, 3600);
			stage.passive();
			stage.equal("in the rain", "The rain stops in 3 min", stage.message());

			rule(stage, "doWeatherCycle", "advance_weather", false);
			stage.passive();
			rule(stage, "doWeatherCycle", "advance_weather", true);
			stage.equal("without a weather cycle", "The weather is here to stay", stage.message());

			Act.lastMessage = "";
			stage.look(0, 0);
			stage.passive();
			stage.equal("not looking up", "", stage.message());
			stage.look(0, -90);
			stage.set(stage.at(0, 5, 0), "stone");
			stage.passive();
			stage.equal("under a roof", "Stone: 3 blocks away", stage.message());
		});
	}

	// ---- clock

	private static void clock() {
		test("clock.hurry", stage -> {
			BlockPos stem = stage.at(0, 1, 2);
			BlockPos flower = stage.at(1, 1, 2);
			stage.set(stem.below(), "end_stone");
			stage.set(stem, "chorus_plant");
			stage.set(flower, "chorus_flower");
			BlockState before = stage.state(flower);
			stage.protectEast(1);
			stage.hold("clock", 1);
			stage.useOn(stem);
			stage.equal("the flower that hangs over protected land", before, stage.state(flower));
			stage.equal("message", "This land is protected", stage.message());
			stage.equal("rest after that", 0, Rest.left(stage.player, "clock.hurry"));
		});

		test("clock.stop_time", stage -> {
			Mob theirs = stage.summon("husk", 3, 0, 0);
			Mob wild = stage.summon("husk", -3, 0, 0);
			stage.protectEast(2);
			stage.hold("clock", 1);
			stage.sneak(true);
			stage.use();
			stage.check("one on protected land goes on", !Compat.hasEffect(theirs, "slowness"));
			stage.check("one outside stops", Compat.hasEffect(wild, "slowness"));
		});

		test("clock.almanac", stage -> {
			stage.hold("clock", 1);
			String[][] times = {
				{"8500", "Day 1, 14:30: dark in 4 min"},
				{"13187", "Day 1, 19:11: dark in 1 min"},
				{"13188", "Day 1, 19:11: light in 8 min"},
				{"42000", "Day 2, 0:00: light in 4 min"},
				{"47500", "Day 2, 5:30: dark in 11 min"},
				{"49000", "Day 3, 7:00: dark in 10 min"},
			};
			for (String[] time : times) {
				command(stage, "time set " + time[0]);
				stage.use();
				stage.equal("at " + time[0], time[1], stage.message());
			}
			rule(stage, "doDaylightCycle", "advance_time", false);
			stage.use();
			rule(stage, "doDaylightCycle", "advance_time", true);
			stage.equal("without a daylight cycle", "Day 3, 7:00: time stands still", stage.message());
			command(stage, "time set 1000");
			stage.equal("left", 1, stage.count("clock"));
		});

		test("clock.hurry", stage -> {
			// Sugar cane grows by a block every 16 random ticks, up to 3 blocks.
			for (int x : new int[] {-3, 3}) {
				stage.set(stage.at(x, -2, 3), "stone");
				stage.set(stage.at(x, -1, 3), "water");
				stage.set(stage.at(x, -1, 2), "dirt");
				stage.set(stage.at(x, 0, 2), "sugar_cane");
			}
			stage.set(stage.at(-3, 1, 2), "sugar_cane");
			stage.hold("clock", 1);

			stage.useOn(stage.at(3, 0, 2));
			for (int y = 0; y < 3; y++) {
				stage.equal("cane " + y, "sugar_cane", stage.block(stage.at(3, y, 2)));
			}
			stage.equal("above it", "air", stage.block(stage.at(3, 3, 2)));
			stage.useOn(stage.at(-3, 0, 2));
			stage.equal("message", "Not ready yet: 30 s left", stage.message());
			stage.equal("while it's resting", "air", stage.block(stage.at(-3, 2, 2)));

			Rest.clear();
			stage.useOn(stage.at(-3, 0, 2));
			stage.equal("after a click on the lowest one", "sugar_cane", stage.block(stage.at(-3, 2, 2)));
			Rest.clear();
			stage.useOn(stage.at(-3, 0, 2));
			stage.equal("message when it's full grown", "This can't grow here right now", stage.message());
			stage.equal("rest after that", 0, Rest.left(stage.player, "clock.hurry"));
		});

		test("clock.hurry", stage -> {
			stage.hold("clock", 1);
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(2, -1, 2), stage.at(4, -1, 4))) {
				stage.set(pos, Compat.block("farmland").defaultBlockState().setValue(BlockStateProperties.MOISTURE, 7));
			}
			stage.set(stage.at(3, 0, 3), "wheat");
			stage.useOn(stage.at(3, 0, 3));
			stage.check("the wheat has grown", ((CropBlock) Compat.block("wheat")).getAge(stage.state(stage.at(3, 0, 3))) > 0);

			Rest.clear();
			stage.set(stage.at(-3, -1, 3), "end_stone");
			stage.set(stage.at(-3, 0, 3), "chorus_flower");
			stage.useOn(stage.at(-3, 0, 3));
			stage.equal("where the chorus flower was", "chorus_plant", stage.block(stage.at(-3, 0, 3)));
			stage.equal("it went further than one block", "chorus_plant", stage.block(stage.at(-3, 1, 3)));

			// One click makes these grow with a probability of 98%.
			stage.set(stage.at(0, 0, 5), "twisting_vines_plant");
			stage.set(stage.at(0, 1, 5), "twisting_vines");
			for (int i = 0; i < 10; i++) {
				Rest.clear();
				stage.useOn(stage.at(0, 0, 5));
			}
			stage.equal("vines, after clicking on the lowest one", "twisting_vines_plant", stage.block(stage.at(0, 2, 5)));
		});

		test("clock.hurry", stage -> {
			stage.hold("clock", 1);
			stage.set(stage.at(0, -1, 3), "dirt");
			for (int y = 0; y < 3; y++) {
				stage.set(stage.at(0, y, 3), Compat.block("bamboo").defaultBlockState().setValue(BlockStateProperties.AGE_1, 1));
			}
			stage.useOn(stage.at(0, 0, 3));
			stage.equal("bamboo", "bamboo", stage.block(stage.at(0, 3, 3)));
			stage.equal("message after it has grown", "", stage.message());
			stage.equal("rest", 30 * 20, Rest.left(stage.player, "clock.hurry"));

			Rest.clear();
			stage.set(stage.at(3, 2, 3), "stone");
			stage.set(stage.at(3, 1, 3), Compat.block("cave_vines").defaultBlockState().setValue(BlockStateProperties.BERRIES, true));
			stage.useOn(stage.at(3, 1, 3));
			stage.check("ripe glow berries are picked", !stage.state(stage.at(3, 1, 3)).getValue(BlockStateProperties.BERRIES));
			stage.equal("the vines below them", "air", stage.block(stage.at(3, 0, 3)));
			for (int i = 0; i < 10; i++) {
				Rest.clear();
				stage.useOn(stage.at(3, 1, 3));
			}
			stage.equal("the vines after some more clicks", "cave_vines_plant", stage.block(stage.at(3, 1, 3)));
		}).after(2, stage -> stage.equal("glow berries", 1, stage.dropped("glow_berries")));

		test("clock.hurry", stage -> {
			stage.hold("clock", 1);
			// All of these would turn into something else.
			stage.set(stage.at(1, 0, 3), "glowstone");
			String[] blocks = {"ice", "farmland", "oak_leaves", "copper_block", "grass_block", "budding_amethyst"};
			for (String block : blocks) {
				BlockPos pos = stage.at(0, 0, 3);
				stage.set(pos, block);
				var before = stage.state(pos);
				for (int i = 0; i < 5; i++) {
					stage.useOn(pos);
				}
				stage.equal(block, before, stage.state(pos));
			}
			stage.equal("message", "", stage.message());
		});

		test("clock.stop_time", stage -> {
			stage.hold("clock", 1);
			stage.sneak(true);
			stage.use();
			stage.equal("message without mobs", "There are no mobs within 8 blocks", stage.message());

			stage.fence();
			stage.spawn("husk", 2, 0, 2);
			stage.spawn("villager", 3, 0, 2);
			stage.spawn("chicken", -3, 3, 2);
			Mob wolf = pet(stage, "wolf", -2, 0, 2);
			Mob guardian = stage.summon("elder_guardian", 0, 0, -5);
			Mob pig = stage.summon("pig", 6, 0, 6);
			stage.use();
			for (Mob mob : new Mob[] {wolf, guardian, pig}) {
				stage.check(Compat.id(mob.getType()) + " isn't stopped", !Compat.hasEffect(mob, "slowness"));
			}
			stage.equal("rest", 60 * 20, Rest.left(stage.player, "clock.stop_time"));
			Mob late = stage.summon("pig", 2, 0, -2);
			stage.use();
			stage.check("nothing happens while it's resting", !Compat.hasEffect(late, "slowness"));
		}).after(50, stage -> {
			Compat.push(find(stage, "husk"), new Vec3(1, 0.4, 0));
		}).after(45, stage -> {
			stage.equal("the villager's health", 20F, find(stage, "villager").getHealth());
			stage.equal("the husk", stage.middle(2, 0, 2).subtract(0, 0.5, 0), find(stage, "husk").position());
			stage.equal("the villager", stage.middle(3, 0, 2).subtract(0, 0.5, 0), find(stage, "villager").position());
			stage.equal("the falling chicken", stage.middle(-3, 3, 2).subtract(0, 0.5, 0), find(stage, "chicken").position());
			stage.check("the husk still has its AI", !find(stage, "husk").isNoAi());
			// The husk is about to go on, and the villager should live to see the end of this.
			Act.effect(find(stage, "villager"), "resistance", 60, 5);
		}).after(65, stage -> {
			stage.check("the chicken lands", find(stage, "chicken").getY() < stage.at(0, 1, 0).getY());
		}).after(60, stage -> {
			// It takes a while, because monsters only look around for someone every now and then.
			Mob husk = find(stage, "husk");
			stage.check("the husk is after the villager again", husk.getTarget() != null && husk.getTarget() == find(stage, "villager"));
			stage.check("and not where it was stopped", !husk.position().equals(stage.middle(2, 0, 2).subtract(0, 0.5, 0)));
		});

		test("clock.stop_time", stage -> {
			Mob ridden = stage.summon("pig", 2, 0, 2);
			Mob free = stage.summon("pig", -2, 0, 2);
			stage.seat(ridden, stage.player);
			stage.check("someone rides the pig", ridden.getFirstPassenger() == stage.player);
			stage.hold("clock", 1);
			stage.sneak(true);
			stage.use();
			stage.check("the pig without a rider is stopped", Compat.hasEffect(free, "slowness"));
			stage.check("the one with a rider isn't", !Compat.hasEffect(ridden, "slowness"));
			stage.seat(ridden);
		});

		test("clock.stop_time", stage -> {
			// Other talents still work on the ones that stand still.
			Mob cow = stage.summon("cow", 0, 0, 2);
			Mob pig = stage.summon("pig", 2, 0, 2);
			stage.hold("clock", 1);
			stage.sneak(true);
			stage.use();
			stage.sneak(false);
			stage.hold("sculk_vein", 5);
			stage.useOn(pig);
			stage.equal("veins left", 4, stage.count("sculk_vein"));
			stage.hold("popped_chorus_fruit", 5);
			stage.useOn(cow);
			stage.equal("fruits left", 4, stage.count("popped_chorus_fruit"));
		}).after(5, stage -> {
			double distance = find(stage, "cow").position().distanceTo(stage.middle(0, 0, 2));
			stage.check("the cow is back where it was, " + distance + " blocks away", distance > 3);
		});

		test("clock.stop_time", stage -> {
			Mob skeleton = (Mob) stage.spawn("skeleton", -4, 0, -2);
			// The helmet is against the sun.
			skeleton.setItemSlot(EquipmentSlot.HEAD, Compat.stack("iron_helmet", 1));
			skeleton.setItemSlot(EquipmentSlot.MAINHAND, Compat.stack("bow", 1));
			stage.summon("iron_golem", 4, 0, -2);
			Creeper creeper = (Creeper) stage.spawn("creeper", 0, 0, 3);
			creeper.setTarget(stage.summon("pig", 0, 0, 5));
		}).after(12, stage -> {
			stage.equal("the creeper is about to explode", 1, ((Creeper) find(stage, "creeper")).getSwellDir());
			stage.hold("clock", 1);
			stage.sneak(true);
			stage.use();
		}).after(95, stage -> {
			stage.check("the creeper didn't", find(stage, "creeper") != null && find(stage, "pig") != null);
			stage.equal("health of what the skeleton shoots at", 100F, find(stage, "iron_golem").getHealth());
		}).after(150, stage -> stage.check("the skeleton shoots again", find(stage, "iron_golem").getHealth() < 100));
	}

	// ---- ice crystal

	private static void iceCrystal() {
		test("ice_crystal.freeze_water", stage -> {
			pool(stage, "water");
			stage.protectEast(1);
			stage.look(0, 23.4F);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("the water outside", "ice", stage.block(stage.at(0, -1, 4)));
			stage.equal("the water on protected land", "water", stage.block(stage.at(1, -1, 4)));
			stage.equal("left", 4, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_water", stage -> {
			pool(stage, "water");
			stage.protectEast(-8);
			stage.look(0, 23.4F);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("the water", "water", stage.block(stage.at(0, -1, 4)));
			stage.equal("message", "This land is protected", stage.message());
			stage.equal("left", 5, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_lava", stage -> {
			BlockPos lava = stage.at(0, -1, 3);
			stage.set(lava.below(), "stone");
			stage.set(lava, "lava");
			stage.protectEast(0);
			stage.look(0, 30);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("protected lava", "lava", stage.block(lava));
			stage.equal("message", "This land is protected", stage.message());
			stage.equal("left", 5, stage.count("ice_crystal"));
		});

		test("ice_crystal.douse", stage -> {
			stage.set(stage.at(2, 0, 0), "fire");
			stage.protectEast(2);
			stage.look(0, -45);
			stage.sneak(true);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("a fire on protected land", "fire", stage.block(stage.at(2, 0, 0)));
			stage.equal("message", "This land is protected", stage.message());
			stage.equal("left", 5, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_water", stage -> {
			pool(stage, "water");
			stage.summon("cow", 1, -1, 5);
			stage.set(stage.at(-1, -1, 5), Compat.block("oak_slab").defaultBlockState().setValue(BlockStateProperties.WATERLOGGED, true));
			stage.set(stage.at(-2, 0, 6), "lily_pad");
			stage.set(stage.at(2, -1, 3), Compat.block("water").defaultBlockState().setValue(BlockStateProperties.LEVEL, 3));
			stage.look(0, 23.4F);
			stage.hold("ice_crystal", 5);
			stage.use();
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-3, -1, 1), stage.at(3, -1, 7))) {
				BlockPos spot = pos.subtract(stage.at(0, -1, 4));
				boolean edge = Math.abs(spot.getX()) == 3 || Math.abs(spot.getZ()) == 3;
				String wanted = edge || List.of(new BlockPos(1, 0, 1), new BlockPos(-2, 0, 2), new BlockPos(2, 0, -1)).contains(spot) ? "water"
					: spot.equals(new BlockPos(-1, 0, 1)) ? "oak_slab" : "ice";
				stage.equal("at " + spot.toShortString(), wanted, stage.block(pos));
			}
			stage.equal("left", 4, stage.count("ice_crystal"));

			// What happens if the button stays down.
			stage.use();
			stage.useOn(stage.at(0, -1, 4));
			stage.equal("on top of the ice", "air", stage.block(stage.at(0, 0, 4)));
			stage.equal("left after clicking on the ice", 4, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_water", stage -> {
			pool(stage, "water");
			stage.look(0, 23.4F);
			stage.hold("ice_crystal", 5);
			stage.sneak(true);
			stage.use();
			stage.equal("while sneaking", "water", stage.block(stage.at(0, -1, 4)));
			stage.sneak(false);
			// The ground below shallow water.
			stage.useOn(stage.at(0, -2, 4));
			stage.equal("the water", "ice", stage.block(stage.at(0, -1, 4)));
			stage.equal("left", 4, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_water", stage -> {
			stage.set(stage.at(0, -2, 0), "stone");
			stage.set(stage.at(0, -1, 0), "water");
			stage.summon("cow", 0, -1, 0);
			stage.look(0, 90);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("the water that the cow stands in", "water", stage.block(stage.at(0, -1, 0)));
			stage.equal("message", "This water can't freeze while someone is in it", stage.message());
			stage.equal("left", 5, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_water", stage -> {
			pool(stage, "water");
			stage.set(stage.at(0, -2, 4), "chest");
			stage.look(0, 23.4F);
			stage.hold("ice_crystal", 5);
			stage.useOn(stage.at(0, -2, 4));
			stage.equal("above a chest that was clicked", "water", stage.block(stage.at(0, -1, 4)));
			stage.equal("left", 5, stage.count("ice_crystal"));
		});

		test("ice_crystal.freeze_lava", stage -> {
			BlockPos lava = stage.at(0, -1, 3);
			stage.set(lava.below(), "stone");
			stage.look(0, 30);
			stage.hold("ice_crystal", 5);
			stage.set(lava, Compat.block("lava").defaultBlockState().setValue(BlockStateProperties.LEVEL, 2));
			stage.use();
			stage.equal("flowing lava", "lava", stage.block(lava));
			stage.set(lava, "lava");
			stage.use();
			stage.equal("a source", "obsidian", stage.block(lava));
			stage.equal("left", 4, stage.count("ice_crystal"));
			stage.use();
			stage.useOn(lava);
			stage.equal("left after clicking on the obsidian", 4, stage.count("ice_crystal"));
		});

		test("ice_crystal.chill", stage -> {
			Mob cow = stage.summon("cow", 0, 0, 2);
			Mob husk = stage.summon("husk", 2, 0, 2);
			Mob pig = stage.summon("pig", 4, 0, 2);
			Mob wolf = pet(stage, "wolf", -2, 0, 2);
			stage.hold("ice_crystal", 5);
			stage.useOn(cow);
			stage.useOn(cow);
			stage.useOn(wolf);
			stage.equal("left", 4, stage.count("ice_crystal"));
			stage.check("Slowness II", stage.has(cow, "slowness", 2));
			stage.check("the wolf isn't frozen", wolf.getTicksFrozen() == 0 && !Compat.hasEffect(wolf, "slowness"));
			stage.useOn(husk);
			stage.equal("message for the undead", "Husk doesn't feel the cold", stage.message());
			Compat.ignite(pig, 5);
			stage.useOn(pig);
			stage.equal("message for a burning pig", "Pig is too hot to freeze", stage.message());
			stage.equal("left after trying those two", 4, stage.count("ice_crystal"));
		}).after(165, stage -> {
			// It hurts every 2 seconds.
			Mob cow = find(stage, "cow");
			stage.equal("health after 8 seconds", 6F, cow.getHealth());
			stage.check("the slowness is over", !Compat.hasEffect(cow, "slowness"));
			stage.useOn(cow);
			stage.equal("left after doing it again", 3, stage.count("ice_crystal"));
			Mob villager = stage.summon("villager", 0, 0, -2);
			stage.useOn(villager);
			stage.equal("frost on a villager", 0, villager.getTicksFrozen());
			stage.equal("left after trying to trade", 3, stage.count("ice_crystal"));
		});

		test("ice_crystal.douse", stage -> {
			stage.set(stage.at(4, 0, 0), "fire");
			stage.set(stage.at(5, 0, 0), "fire");
			stage.set(stage.at(0, -1, 3), "soul_soil");
			stage.set(stage.at(0, 0, 3), "soul_fire");
			stage.look(0, -45);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("without sneaking", "fire", stage.block(stage.at(4, 0, 0)));
			stage.sneak(true);
			stage.use();
			stage.equal("4 blocks away", "air", stage.block(stage.at(4, 0, 0)));
			stage.equal("5 blocks away", "fire", stage.block(stage.at(5, 0, 0)));
			stage.equal("the soul fire", "air", stage.block(stage.at(0, 0, 3)));
			waitForCooldown(stage);
			stage.use();
			stage.equal("left", 4, stage.count("ice_crystal"));

			stage.player.setRemainingFireTicks(100);
			stage.use();
			stage.check("the player is out", !stage.player.isOnFire());
			waitForCooldown(stage);
			stage.player.setRemainingFireTicks(100);
			stage.useOn(stage.at(0, -1, 1));
			stage.check("the same with a click on the ground", !stage.player.isOnFire());
			stage.equal("left in the end", 2, stage.count("ice_crystal"));
		});

		test("ice_crystal.douse", stage -> {
			stage.set(stage.at(0, 0, 0), "lava");
			stage.player.baseTick();
			stage.player.baseTick();
			stage.player.setRemainingFireTicks(100);
			stage.check("the player burns in the lava", stage.player.isInLava() && stage.player.isOnFire());
			stage.look(0, -45);
			stage.sneak(true);
			stage.hold("ice_crystal", 5);
			stage.use();
			stage.equal("message", "Get out of the lava first", stage.message());
			stage.equal("left", 5, stage.count("ice_crystal"));
		});
	}

	// ---- torchflower

	private static void torchflower() {
		test("torchflower.ignite", stage -> {
			Mob cow = stage.summon("cow", 0, 0, 2);
			stage.protectEast(0);
			stage.hold("torchflower", 5);
			stage.useOn(cow);
			stage.check("a cow on protected land doesn't burn", !cow.isOnFire());
			stage.equal("message", "This land is protected", stage.message());
			stage.equal("left", 5, stage.count("torchflower"));
		});

		test("torchflower.ignite", stage -> {
			Mob pig = stage.summon("pig", 2, 0, 2);
			stage.hold("saddle", 1);
			stage.useOn(pig);
			stage.equal("saddles left", 0, stage.count("saddle"));
			stage.hold("torchflower", 5);
			stage.useOn(pig);
			stage.check("a saddled pig is there to be ridden", !pig.isOnFire());
			Mob villager = stage.summon("villager", 0, 0, 2);
			stage.useOn(villager);
			stage.equal("left after trying to trade", 5, stage.count("torchflower"));
			Mob bee = stage.summon("bee", -2, 0, 2);
			stage.useOn(bee);
			stage.equal("left after feeding a bee", 4, stage.count("torchflower"));
			Mob allay = stage.summon("allay", -4, 0, 2);
			stage.useOn(allay);
			stage.equal("what the allay got", "torchflower", Compat.id(allay.getMainHandItem().getItem()));
			Mob mooshroom = stage.summon("mooshroom", 5, 0, 0);
			stage.useOn(mooshroom);
			stage.equal("left in the end", 3, stage.count("torchflower"));
			stage.check("the mooshroom doesn't burn", !mooshroom.isOnFire());
			stage.check("none of the others burns", !villager.isOnFire() && !bee.isOnFire() && !allay.isOnFire());
		});

		test("torchflower.bright_eyes", stage -> {
			stage.hold("torchflower", 1);
			stage.passive();
			stage.check("not in the main hand", !Compat.hasEffect(stage.player, "night_vision"));
			stage.offhand("torchflower");
			stage.passive();
			stage.check("Night Vision", stage.has(stage.player, "night_vision", 1));
			stage.equal("how long it lasts afterwards", 15 * 20, stage.player.getActiveEffects().iterator().next().getDuration());
		});

		test("torchflower.ignite", stage -> {
			Mob husk = stage.summon("husk", 0, 0, 2);
			Mob blaze = stage.summon("blaze", 2, 0, 2);
			Mob wolf = pet(stage, "wolf", -2, 0, 2);
			Mob guardian = stage.summon("elder_guardian", 0, 0, -4);
			stage.hold("torchflower", 5);
			stage.useOn(husk);
			stage.equal("fire", 8 * 20, husk.getRemainingFireTicks());
			stage.useOn(husk);
			stage.useOn(wolf);
			stage.useOn(guardian);
			stage.equal("left", 4, stage.count("torchflower"));
			stage.check("the wolf and the elder guardian aren't burning", !wolf.isOnFire() && !guardian.isOnFire());
			stage.useOn(blaze);
			stage.equal("message", "Blaze doesn't burn", stage.message());
			stage.set(stage.at(4, -1, 2), "water");
			stage.set(stage.at(4, -2, 2), "stone");
			stage.summon("cow", 4, -1, 2);
		}).after(5, stage -> {
			stage.useOn(find(stage, "cow"));
			stage.equal("message for the wet cow", "Cow is too wet to burn", stage.message());
			stage.equal("left in the end", 4, stage.count("torchflower"));
		});
	}

	// ---- pitcher plant

	private static void pitcherPlant() {
		test("pitcher_plant.watering_can", stage -> {
			for (int x = -1; x <= 1; x++) {
				stage.set(stage.at(x, -1, 2), "farmland");
			}
			stage.protectEast(1);
			stage.hold("pitcher_plant", 5);
			stage.useOn(stage.at(0, -1, 2));
			stage.equal("moisture outside", 7, stage.state(stage.at(-1, -1, 2)).getValue(BlockStateProperties.MOISTURE));
			stage.equal("moisture on protected land", 0, stage.state(stage.at(1, -1, 2)).getValue(BlockStateProperties.MOISTURE));
		});

		test("pitcher_plant.sip", stage -> {
			stage.hold("pitcher_plant", 5);
			stage.use();
			stage.equal("left while healthy", 5, stage.count("pitcher_plant"));
			stage.player.setHealth(10);
			Act.effect(stage.player, "poison", 30, 1);
			Act.effect(stage.player, "speed", 30, 1);
			stage.use();
			stage.equal("health", 16F, stage.player.getHealth());
			stage.check("no poison", !Compat.hasEffect(stage.player, "poison"));
			stage.check("still fast", Compat.hasEffect(stage.player, "speed"));
			stage.use();
			stage.equal("health in the end", 20F, stage.player.getHealth());
			stage.use();
			stage.equal("left", 3, stage.count("pitcher_plant"));
			Act.effect(stage.player, "weakness", 30, 1);
			stage.use();
			stage.check("a bad effect is enough", !Compat.hasEffect(stage.player, "weakness"));
			stage.equal("left in the end", 2, stage.count("pitcher_plant"));
		});

		test("pitcher_plant.watering_can", stage -> {
			CropBlock wheat = (CropBlock) Compat.block("wheat");
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-4, -1, 0), stage.at(4, -1, 8))) {
				stage.set(pos, "farmland");
				stage.set(pos.above(), "wheat");
			}
			stage.hold("pitcher_plant", 5);
			stage.useOn(stage.at(0, 0, 4));
			int grown = 0;
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-4, -1, 0), stage.at(4, -1, 8))) {
				boolean edge = Math.abs(pos.getX() - stage.at(0, 0, 4).getX()) == 4 || Math.abs(pos.getZ() - stage.at(0, 0, 4).getZ()) == 4;
				stage.equal("moisture " + (edge ? "outside" : "inside"), edge ? 0 : 7, stage.state(pos).getValue(BlockStateProperties.MOISTURE));
				int age = wheat.getAge(stage.state(pos.above()));
				stage.check("wheat outside stays as it is", !edge || age == 0);
				stage.check("no more than two stages", age <= 2);
				grown += age;
			}
			stage.check("some of the wheat has grown", grown > 0);
			stage.equal("left", 5, stage.count("pitcher_plant"));
			stage.useOn(stage.at(4, -1, 8));
			stage.equal("message", "Not ready yet: 30 s left", stage.message());
			stage.equal("far corner while it's resting", 0, stage.state(stage.at(4, -1, 8)).getValue(BlockStateProperties.MOISTURE));
		});

		test("pitcher_plant.watering_can", stage -> {
			stage.set(stage.at(0, -1, 2), Compat.block("farmland").defaultBlockState().setValue(BlockStateProperties.MOISTURE, 7));
			stage.hold("pitcher_plant", 5);
			stage.useOn(stage.at(0, -1, 2));
			stage.equal("message for a wet field", "This field has all it needs", stage.message());
			stage.equal("rest after that", 0, Rest.left(stage.player, "pitcher_plant.watering_can"));
			stage.equal("on the farmland", "air", stage.block(stage.at(0, 0, 2)));
			stage.sneak(true);
			stage.useOn(stage.at(0, -1, 2));
			stage.equal("planted while sneaking", "pitcher_plant", stage.block(stage.at(0, 0, 2)));
			stage.equal("left", 4, stage.count("pitcher_plant"));
		});

		test("pitcher_plant.watering_can", stage -> {
			BlockPos gate = stage.at(-1, 0, 2);
			BlockPos bush = stage.at(1, 0, 2);
			stage.set(gate.below(), "farmland");
			stage.set(gate, "oak_fence_gate");
			stage.set(bush.below(), "farmland");
			stage.set(bush, Compat.block("sweet_berry_bush").defaultBlockState().setValue(BlockStateProperties.AGE_3, 3));
			stage.hold("pitcher_plant", 5);
			stage.useOn(gate);
			stage.check("the gate opens", stage.state(gate).getValue(BlockStateProperties.OPEN));
			stage.useOn(bush);
			stage.equal("the bush after picking its berries", 1, stage.state(bush).getValue(BlockStateProperties.AGE_3));
			stage.equal("moisture", 0, stage.state(gate.below()).getValue(BlockStateProperties.MOISTURE));
			// Now it's growing again.
			stage.useOn(bush);
			stage.equal("moisture after a click on the bush without berries", 7, stage.state(gate.below()).getValue(BlockStateProperties.MOISTURE));
		});

		test("pitcher_plant.bug_trap", stage -> {
			stage.hold("pitcher_plant", 10);
			for (String type : new String[] {"silverfish", "endermite", "cave_spider"}) {
				Mob bug = stage.summon(type, 0, 0, 2);
				stage.useOn(bug);
				stage.check(type + " is gone", bug.isRemoved());
				// Since 26.4, Minecraft doesn't let items near mobs either while they're on cooldown.
				waitForCooldown(stage);
			}
			stage.equal("left", 7, stage.count("pitcher_plant"));
			Mob named = stage.summon("silverfish", 0, 0, 2);
			named.setCustomName(Component.literal("Steve"));
			Mob spider = stage.summon("spider", 2, 0, 2);
			stage.useOn(spider);
			stage.useOn(named);
			stage.check("a spider is too large, and a named one is safe", spider.isAlive() && named.isAlive());
			stage.equal("message", "The plant won't eat anyone who has a name", stage.message());
			stage.equal("left in the end", 7, stage.count("pitcher_plant"));
		}).after(2, stage -> stage.equal("slimeballs", 6, stage.dropped("slime_ball")));

		test("pitcher_plant.bug_trap", stage -> {
			stage.player.setHealth(10);
			stage.hold("pitcher_plant", 5);
			stage.useOn(stage.summon("silverfish", 0, 0, 2));
			// The button is still down, and there's nothing left to click on.
			stage.use();
			stage.equal("left", 4, stage.count("pitcher_plant"));
			stage.equal("health", 10F, stage.player.getHealth());
		});
	}

	// ----

	/** 7 blocks across and one block deep, in front of the player. */
	private static void pool(Stage stage, String fluid) {
		for (BlockPos pos : BlockPos.betweenClosed(stage.at(-3, -2, 1), stage.at(3, -2, 7))) {
			stage.set(pos, "stone");
			stage.set(pos.above(), fluid);
		}
	}

	private static Mob pet(Stage stage, String type, int x, int y, int z) {
		TamableAnimal pet = (TamableAnimal) stage.summon(type, x, y, z);
		pet.tame(stage.player);
		return pet;
	}

	/** Fake players don't tick, so their items never get ready again by themselves. */
	private static void waitForCooldown(Stage stage) {
		for (int i = 0; i < 20; i++) {
			stage.player.getCooldowns().tick();
		}
	}

	private static Mob find(Stage stage, String type) {
		return stage.mobs().stream().filter(mob -> Compat.id(mob.getType()).equals(type)).findFirst().orElse(null);
	}

	/** Commands have kept their names where methods haven't. */
	private static void command(Stage stage, String command) {
		var server = stage.level.getServer();
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), command);
	}

	/** Except for the game rules. The name that this version doesn't know does nothing. */
	private static void rule(Stage stage, String oldName, String newName, boolean on) {
		command(stage, "gamerule " + oldName + " " + on);
		command(stage, "gamerule " + newName + " " + on);
	}
}

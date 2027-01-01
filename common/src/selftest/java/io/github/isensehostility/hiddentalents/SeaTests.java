package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.LayeredCauldronBlock;
import net.minecraft.world.level.block.MultifaceBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

final class SeaTests {
	private SeaTests() {
	}

	static void register() {
		nautilusShell();
		heartOfTheSea();
		prismarineCrystals();
		glowInkSac();
	}

	private static void nautilusShell() {
		test("nautilus_shell.deep_breath", stage -> {
			stage.hold("nautilus_shell", 2);
			stage.use();
			stage.check("Water Breathing", stage.has(stage.player, "water_breathing", 1));
			stage.equal("ticks", 45 * 20, stage.player.getEffect(MobEffects.WATER_BREATHING).getDuration());
			stage.equal("left", 2, stage.count("nautilus_shell"));
			Compat.removeEffect(stage.player, "water_breathing");
			stage.use();
			stage.check("has to rest", !Compat.hasEffect(stage.player, "water_breathing"));
			stage.equal("message", "Not ready yet: 2:00 left", stage.message());
		});

		test("nautilus_shell.deep_breath", stage -> {
			stage.hold("nautilus_shell", 1);
			Act.effect(stage.player, "water_breathing", 180, 1);
			stage.use();
			stage.equal("message with a potion", "You have enough breath already", stage.message());
			Compat.removeEffect(stage.player, "water_breathing");
			stage.use();
			stage.check("that took no breath from the shell", Compat.hasEffect(stage.player, "water_breathing"));
		});

		test("nautilus_shell.pocket_sea", stage -> {
			BlockPos cauldron = stage.at(0, 0, 2);
			stage.set(cauldron, "cauldron");
			stage.hold("nautilus_shell", 2);
			stage.useOn(cauldron);
			stage.equal("cauldron", "water_cauldron", stage.block(cauldron));
			stage.equal("water", 3, stage.state(cauldron).getValue(LayeredCauldronBlock.LEVEL));
			stage.useOn(cauldron);
			stage.equal("left", 2, stage.count("nautilus_shell"));
			stage.check("a full one doesn't make you breathe", !Compat.hasEffect(stage.player, "water_breathing"));
			stage.set(cauldron, "lava_cauldron");
			stage.useOn(cauldron);
			stage.equal("one with lava", "lava_cauldron", stage.block(cauldron));
		});

		test("nautilus_shell.dolphin_gift", stage -> {
			Mob dolphin = stage.summon("dolphin", 0, 0, 2);
			Mob cow = stage.summon("cow", 2, 0, 2);
			stage.hold("nautilus_shell", 5);
			stage.useOn(cow);
			stage.equal("left after offering it to a cow", 5, stage.count("nautilus_shell"));
			stage.check("nothing from the cow", !Compat.hasEffect(stage.player, "dolphins_grace"));
			stage.useOn(dolphin);
			stage.useOn(dolphin);
			stage.equal("left", 4, stage.count("nautilus_shell"));
			stage.check("Dolphin's Grace", stage.has(stage.player, "dolphins_grace", 1));
			stage.equal("ticks", 180 * 20, stage.player.getEffect(MobEffects.DOLPHINS_GRACE).getDuration());
			Compat.removeEffect(stage.player, "dolphins_grace");
			Act.effect(stage.player, "dolphins_grace", 15, 1);
			stage.useOn(dolphin);
			stage.equal("left when it was running out", 3, stage.count("nautilus_shell"));
			stage.equal("ticks then", 180 * 20, stage.player.getEffect(MobEffects.DOLPHINS_GRACE).getDuration());
		});
	}

	private static void heartOfTheSea() {
		test("heart_of_the_sea.call_rain", stage -> {
			stage.hold("heart_of_the_sea", 1);
			stage.use();
			stage.check("it rains", Compat.isRaining(stage.level));
			stage.check("for 10 to 20 minutes, not " + Compat.weatherLeft(stage.level), Compat.weatherLeft(stage.level) >= 12000 && Compat.weatherLeft(stage.level) <= 24000);
			stage.use();
			stage.check("it still rains", Compat.isRaining(stage.level));
			stage.equal("message", "Not ready yet: 10:00 left", stage.message());
			stage.equal("left", 1, stage.count("heart_of_the_sea"));
		}).after(30, stage -> stage.check("the rain has really come", stage.level.isRaining()));

		test("heart_of_the_sea.call_rain", stage -> {
			Compat.setRain(stage.level, true, 6000);
			stage.hold("heart_of_the_sea", 1);
			stage.use();
			stage.check("no more rain", !Compat.isRaining(stage.level));
			stage.check("for 10 minutes at least, not " + Compat.weatherLeft(stage.level), Compat.weatherLeft(stage.level) >= 12000);
		}).after(5, stage -> stage.check("it stays dry", !Compat.isRaining(stage.level)));

		test("heart_of_the_sea.call_rain", stage -> stage.set(stage.at(0, 2, 0), "stone")).after(20, stage -> {
			stage.waitForSky(false);
			stage.hold("heart_of_the_sea", 1);
			stage.use();
			stage.check("no rain from under a roof", !Compat.isRaining(stage.level));
			stage.equal("message", "This only works under the open sky", stage.message());
			stage.set(stage.at(0, 2, 0), "air");
		}).after(20, stage -> {
			stage.waitForSky(true);
			gameRule(stage, false);
			stage.use();
			stage.check("no rain against the game rule", !Compat.isRaining(stage.level));
			stage.equal("message", "The weather never changes in this world", stage.message());
			gameRule(stage, true);
			Talent callRain = Talents.ALL.stream().filter(talent -> talent.id().equals("heart_of_the_sea.call_rain")).findFirst().orElseThrow();
			for (var dimension : List.of(Level.NETHER, Level.END)) {
				stage.forgetMessage();
				callRain.perform(new Act(stage.player, stage.level.getServer().getLevel(dimension), InteractionHand.MAIN_HAND, stage.player.getMainHandItem(), null, null));
				stage.check("no rain from another dimension", !Compat.isRaining(stage.level));
				stage.equal("message there", "There is no weather here", stage.message());
			}
			stage.use();
			stage.check("none of that made it rest", Compat.isRaining(stage.level));
		});

		test("heart_of_the_sea.sea_blood", stage -> {
			stage.offhand("heart_of_the_sea");
			stage.passive();
			stage.check("nothing on land", !Compat.hasEffect(stage.player, "conduit_power"));
			dive(stage);
			stage.passive();
			stage.check("Conduit Power", stage.has(stage.player, "conduit_power", 1));
			int ticks = stage.player.getEffect(MobEffects.CONDUIT_POWER).getDuration();
			stage.check("it lasts until long after the next look, but not much longer: " + ticks, ticks >= 60 && ticks <= 200);
			stage.check("without particles", !stage.player.getEffect(MobEffects.CONDUIT_POWER).isVisible());
			stage.player.setItemInHand(InteractionHand.OFF_HAND, ItemStack.EMPTY);
			stage.hold("heart_of_the_sea", 1);
			Compat.removeEffect(stage.player, "conduit_power");
			stage.passive();
			stage.check("nothing in the main hand", !Compat.hasEffect(stage.player, "conduit_power"));
		});

		test("heart_of_the_sea.sea_sense", stage -> {
			stage.hold("heart_of_the_sea", 1);
			stage.sneak(true);
			stage.use();
			// The test world has no structures.
			stage.equal("message", "There is no ocean monument anywhere near", stage.message());
			stage.check("no rain", !Compat.isRaining(stage.level));
			stage.use();
			stage.equal("message while holding the button down", "There is no ocean monument anywhere near", stage.message());
		}).after(80, stage -> {
			stage.use();
			stage.equal("message 4 seconds later", "Not ready yet: 6 s left", stage.message());
		}).after(120, stage -> {
			stage.use();
			stage.equal("message after a rest", "There is no ocean monument anywhere near", stage.message());
			stage.equal("left", 1, stage.count("heart_of_the_sea"));
		});

		test("heart_of_the_sea.sea_sense", stage -> {
			Act act = new Act(stage.player, stage.level, InteractionHand.MAIN_HAND, stage.hold("heart_of_the_sea", 1), null, null);
			SeaTalents.tellMonument(act, stage.at(1000, -140, -1000));
			stage.equal("message", "Ocean monument: 1410 blocks north-east", stage.message());
			SeaTalents.tellMonument(act, stage.at(-333, -140, 20));
			stage.equal("message", "Ocean monument: 330 blocks west", stage.message());
			SeaTalents.tellMonument(act, stage.at(10, -140, 10));
			stage.equal("message", "There is an ocean monument right here", stage.message());
		});
	}

	private static void prismarineCrystals() {
		test("prismarine_crystals.revive_coral", stage -> {
			BlockPos spot = stage.at(0, 0, 2);
			stage.set(stage.at(1, 0, 2), "stone");
			stage.hold("prismarine_crystals", 64);
			int left = 64;
			for (String kind : new String[] {"tube", "brain", "bubble", "fire", "horn"}) {
				for (String shape : new String[] {"_coral", "_coral_fan", "_coral_wall_fan"}) {
					BlockState dead = Compat.block("dead_" + kind + shape).defaultBlockState().setValue(BlockStateProperties.WATERLOGGED, true);
					if (shape.equals("_coral_wall_fan")) {
						dead = dead.setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.WEST);
					}
					stage.set(spot, dead);
					stage.useOn(spot);
					stage.equal("revived", kind + shape, stage.block(spot));
					stage.check(kind + shape + " is still in water", stage.state(spot).getValue(BlockStateProperties.WATERLOGGED));
					stage.check(kind + shape + " still faces west", !shape.equals("_coral_wall_fan")
						|| stage.state(spot).getValue(BlockStateProperties.HORIZONTAL_FACING) == Direction.WEST);
					stage.equal("left", --left, stage.count("prismarine_crystals"));
				}
				stage.set(spot, "dead_" + kind + "_coral_block");
				stage.set(spot.above(), "water");
				stage.useOn(spot);
				stage.equal("revived", kind + "_coral_block", stage.block(spot));
				stage.equal("left", --left, stage.count("prismarine_crystals"));
				stage.set(spot.above(), "air");
			}
			// Water next to it is enough, and doesn't get into it.
			stage.set(spot.above(), "water");
			stage.set(spot, Compat.block("dead_horn_coral").defaultBlockState().setValue(BlockStateProperties.WATERLOGGED, false));
			stage.useOn(spot);
			stage.equal("revived", "horn_coral", stage.block(spot));
			stage.check("no water in it", !stage.state(spot).getValue(BlockStateProperties.WATERLOGGED));
		});

		test("prismarine_crystals.revive_coral", stage -> {
			BlockPos spot = stage.at(0, 0, 2);
			stage.hold("prismarine_crystals", 5);
			for (String dead : new String[] {"dead_fire_coral", "dead_fire_coral_block"}) {
				stage.set(spot, dead);
				if (dead.equals("dead_fire_coral")) {
					stage.set(spot, stage.state(spot).setValue(BlockStateProperties.WATERLOGGED, false));
				}
				stage.forgetMessage();
				stage.useOn(spot);
				stage.equal("on dry land", dead, stage.block(spot));
				stage.equal("message", "Coral only lives in water", stage.message());
			}
			stage.equal("left", 5, stage.count("prismarine_crystals"));
			// Now once more in a hole full of water, for long enough to see that it doesn't die again.
			stage.set(spot, "air");
			stage.set(stage.at(0, -3, 2), "stone");
			for (Direction side : Direction.Plane.HORIZONTAL) {
				stage.set(stage.at(0, -2, 2).relative(side), "stone");
			}
			stage.set(stage.at(0, -1, 2), "water");
			stage.set(stage.at(0, -2, 2), "dead_fire_coral_block");
			stage.useOn(stage.at(0, -2, 2));
			stage.equal("left", 4, stage.count("prismarine_crystals"));
		}).after(110, stage -> {
			stage.equal("a while later", "fire_coral_block", stage.block(stage.at(0, -2, 2)));
			dive(stage);
			stage.useOn(stage.at(0, -2, 2));
			stage.equal("left after clicking living coral", 4, stage.count("prismarine_crystals"));
		});

		test("prismarine_crystals.sea_eyes", stage -> {
			stage.hold("prismarine_crystals", 5);
			stage.use();
			stage.equal("left on land", 5, stage.count("prismarine_crystals"));
			dive(stage);
			stage.use();
			stage.use();
			stage.equal("left", 4, stage.count("prismarine_crystals"));
			stage.check("Night Vision", stage.has(stage.player, "night_vision", 1));
			stage.equal("ticks", 90 * 20, stage.player.getEffect(MobEffects.NIGHT_VISION).getDuration());
			for (int seconds : new int[] {21, 19}) {
				Compat.removeEffect(stage.player, "night_vision");
				Act.effect(stage.player, "night_vision", seconds, 1);
				stage.use();
				stage.equal("left with " + seconds + " seconds to go", seconds > 20 ? 4 : 3, stage.count("prismarine_crystals"));
			}
			stage.equal("ticks", 90 * 20, stage.player.getEffect(MobEffects.NIGHT_VISION).getDuration());
		});
	}

	private static void glowInkSac() {
		test("glow_ink_sac.paint", stage -> {
			stage.land = pos -> pos.getY() >= stage.at(0, 0, 0).getY();
			stage.hold("glow_ink_sac", 5);
			stage.useOn(stage.at(0, -1, 2));
			stage.equal("above the clicked block, on protected land", "air", stage.block(stage.at(0, 0, 2)));
			stage.equal("left", 5, stage.count("glow_ink_sac"));
		});

		test("glow_ink_sac.splat", stage -> {
			Mob cow = stage.summon("cow", 0, 0, 2);
			Mob wolf = stage.summon("wolf", 2, 0, 2);
			Mob wither = stage.summon("wither", -4, 0, 4);
			((TamableAnimal) wolf).tame(stage.player);
			stage.hold("glow_ink_sac", 5);
			stage.useOn(wolf);
			stage.useOn(wither);
			stage.equal("left after the wrong ones", 5, stage.count("glow_ink_sac"));
			stage.check("your own wolf doesn't glow", !Compat.hasEffect(wolf, "glowing"));
			stage.check("a wither doesn't", !Compat.hasEffect(wither, "glowing"));
			stage.sneak(true);
			stage.useOn(cow);
			stage.check("nor does a cow while sneaking", !Compat.hasEffect(cow, "glowing"));
			stage.sneak(false);
			stage.useOn(cow);
			stage.useOn(cow);
			stage.equal("left", 4, stage.count("glow_ink_sac"));
			stage.check("the cow does", stage.has(cow, "glowing", 1));
			stage.equal("ticks", 60 * 20, cow.getEffect(MobEffects.GLOWING).getDuration());
		});

		test("glow_ink_sac.splat", stage -> {
			// Those who take the ink or want to trade still get to do that.
			Mob allay = stage.summon("allay", 0, 0, 2);
			stage.hold("glow_ink_sac", 5);
			stage.useOn(allay);
			stage.equal("the allay takes", "glow_ink_sac", Compat.id(allay.getMainHandItem().getItem()));
			stage.check("it doesn't glow", !Compat.hasEffect(allay, "glowing"));
			stage.useOn(allay);
			stage.check("it does with its hands full", Compat.hasEffect(allay, "glowing"));
			stage.equal("left", 3, stage.count("glow_ink_sac"));

			Mob trader = stage.summon("wandering_trader", 2, 0, 2);
			stage.useOn(trader);
			stage.check("the trader glows", Compat.hasEffect(trader, "glowing"));
			stage.check("and doesn't trade yet", ((Merchant) trader).getTradingPlayer() == null);
			stage.useOn(trader);
			stage.check("now it trades", ((Merchant) trader).getTradingPlayer() == stage.player);
			stage.equal("left", 2, stage.count("glow_ink_sac"));
		});

		test("glow_ink_sac.paint", stage -> {
			BlockPos wall = stage.at(0, 0, 3);
			BlockPos spot = stage.at(0, 0, 2);
			stage.set(wall, "stone");
			stage.hold("glow_ink_sac", 10);
			stage.useOn(wall, Direction.NORTH);
			stage.equal("painted", "glow_lichen", stage.block(spot));
			stage.equal("on", "[south]", MultifaceBlock.availableFaces(stage.state(spot)).toString());
			stage.equal("left", 9, stage.count("glow_ink_sac"));
			stage.useOn(stage.at(0, -1, 2));
			stage.equal("then on", "[down, south]", MultifaceBlock.availableFaces(stage.state(spot)).toString());
			stage.check("in the air", !stage.state(spot).getValue(BlockStateProperties.WATERLOGGED));
			stage.useOn(wall, Direction.NORTH);
			stage.useOn(spot);
			stage.equal("left", 8, stage.count("glow_ink_sac"));

			stage.set(spot, "water");
			stage.useOn(wall, Direction.NORTH);
			stage.equal("painted under water", "glow_lichen", stage.block(spot));
			stage.check("the water is still there", stage.state(spot).getValue(BlockStateProperties.WATERLOGGED));
			stage.equal("left", 7, stage.count("glow_ink_sac"));

			for (String taken : new String[] {"torch", "lava"}) {
				stage.set(spot, taken);
				stage.useOn(wall, Direction.NORTH);
				stage.equal("a spot with something in it", taken, stage.block(spot));
			}
			stage.set(spot, "air");
			for (String block : new String[] {"oak_slab", "chest", "crafting_table", "note_block"}) {
				stage.set(wall, block);
				stage.useOn(wall, Direction.NORTH);
				stage.equal("next to " + block, "air", stage.block(spot));
			}
			stage.set(wall, "stone");
			stage.sneak(true);
			stage.useOn(wall, Direction.NORTH);
			stage.equal("while sneaking", "air", stage.block(spot));
			stage.equal("left", 7, stage.count("glow_ink_sac"));
		});

		test("glow_ink_sac.paint", stage -> {
			// The outside of a door is a full face as well.
			BlockPos door = stage.at(0, 0, 3);
			stage.set(door, Compat.block("oak_door").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.SOUTH));
			stage.hold("glow_ink_sac", 5);
			stage.useOn(door, Direction.NORTH);
			stage.check("the door opens", stage.state(door).getValue(BlockStateProperties.OPEN));
			stage.equal("no paint on it", "air", stage.block(stage.at(0, 0, 2)));
			stage.equal("left", 5, stage.count("glow_ink_sac"));

			// A full composter gives its bone meal, also from the side.
			BlockPos composter = stage.at(-2, 0, 2);
			stage.set(composter, Compat.block("composter").defaultBlockState().setValue(ComposterBlock.LEVEL, 8));
			stage.useOn(composter, Direction.NORTH);
			stage.equal("layers in the composter", 0, stage.state(composter).getValue(ComposterBlock.LEVEL));
			stage.equal("no paint on that either", "air", stage.block(composter.north()));
			stage.useOn(composter, Direction.NORTH);
			stage.equal("paint on an empty one", "glow_lichen", stage.block(composter.north()));
			stage.hold("glow_ink_sac", 5);

			// Signs take the ink the way they always did.
			BlockPos sign = stage.at(2, 0, 2);
			command(stage, "setblock " + sign.getX() + " " + sign.getY() + " " + sign.getZ() + " oak_sign{front_text:{messages:['\"Hi\"','\"\"','\"\"','\"\"']},back_text:{messages:['\"Hi\"','\"\"','\"\"','\"\"']}}");
			stage.equal("sign", "oak_sign", stage.block(sign));
			stage.useOn(sign, Direction.NORTH);
			stage.equal("left after the sign", 4, stage.count("glow_ink_sac"));
			for (Direction side : Direction.values()) {
				stage.check("no paint next to it", !stage.block(sign.relative(side)).equals("glow_lichen"));
			}
		});

		test("glow_ink_sac.ink_cloud", stage -> {
			Mob near = stage.summon("zombie", 0, 0, 5);
			Mob far = stage.summon("zombie", 0, 0, 7);
			Mob busy = stage.summon("zombie", 3, 0, 0);
			Mob wither = stage.summon("wither", -4, 0, 0);
			for (Mob mob : new Mob[] {near, far, wither}) {
				mob.setTarget(stage.player);
			}
			busy.setTarget(near);
			stage.hold("glow_ink_sac", 5);
			stage.use();
			stage.check("nothing without sneaking", !Compat.hasEffect(stage.player, "invisibility"));
			stage.sneak(true);
			stage.use();
			stage.use();
			stage.equal("left", 4, stage.count("glow_ink_sac"));
			stage.check("invisible", stage.has(stage.player, "invisibility", 1));
			stage.equal("ticks", 6 * 20, stage.player.getEffect(MobEffects.INVISIBILITY).getDuration());
			stage.check("the one 5 blocks away loses sight", near.getTarget() == null);
			stage.check("the one 7 blocks away doesn't", far.getTarget() == stage.player);
			stage.check("the one after somebody else doesn't", busy.getTarget() == near);
			stage.check("a wither doesn't", wither.getTarget() == stage.player);
			stage.equal("message", "Not ready yet: 6 s left", stage.message());
		});

		test("glow_ink_sac.ink_cloud", stage -> {
			// Somebody who drank a potion can still get rid of a zombie that way, and keeps the potion.
			Mob zombie = stage.summon("zombie", 0, 0, 5);
			zombie.setTarget(stage.player);
			Act.effect(stage.player, "invisibility", 180, 1);
			stage.hold("glow_ink_sac", 5);
			stage.sneak(true);
			stage.use();
			stage.check("the zombie loses sight", zombie.getTarget() == null);
			stage.equal("ticks", 180 * 20, stage.player.getEffect(MobEffects.INVISIBILITY).getDuration());
			stage.use();
			stage.equal("left", 4, stage.count("glow_ink_sac"));
		}).after(121, stage -> {
			stage.use();
			stage.equal("left after a rest", 3, stage.count("glow_ink_sac"));
		});

		test("glow_ink_sac.ink_cloud", stage -> ((Mob) stage.spawn("creeper", 0, 0, 2)).setTarget(stage.player)).after(15, stage -> {
			stage.equal("creepers", 1, stage.mobs().size());
			stage.check("it hisses", ((Creeper) stage.mobs().get(0)).getSwellDir() > 0);
			stage.hold("glow_ink_sac", 1);
			stage.sneak(true);
			stage.use();
		}).after(40, stage -> {
			stage.equal("creepers that didn't blow up", 1, stage.mobs().size());
			stage.check("no more hissing", ((Creeper) stage.mobs().get(0)).getSwellDir() < 0);
		});

		// Mobs that were hit don't let go as easily.
		test("glow_ink_sac.ink_cloud", stage -> {
			stage.spawn("husk", 2, 0, 3);
			stage.spawn("hoglin", -2, 0, 3);
			stage.fence();
			// Mobs share how far they can see, and the last test may have left that at almost nothing. They look around once a second.
		}).after(25, stage -> {
			stage.equal("mobs", 2, stage.mobs().size());
			for (Mob mob : stage.mobs()) {
				// Back to where they were, because the cloud doesn't reach far.
				mob.getNavigation().stop();
				mob.setPos(stage.middle(Compat.id(mob.getType()).equals("husk") ? 2 : -2, 0, 3).subtract(0, 0.5, 0));
				Compat.hurt(stage.level, mob, stage.player, 1);
			}
		}).after(5, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check(Compat.id(mob.getType()) + " is angry", isAfter(mob, stage));
			}
			stage.hold("glow_ink_sac", 1);
			stage.sneak(true);
			stage.use();
		}).after(20, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check(Compat.id(mob.getType()) + " has lost sight", !isAfter(mob, stage));
				double sight = mob.getAttributeValue(Attributes.FOLLOW_RANGE);
				stage.check(Compat.id(mob.getType()) + " doesn't see far: " + sight, sight > 0 && sight < 1);
				spot(mob, stage);
			}
		}).after(3, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check(Compat.id(mob.getType()) + " doesn't find the player again", !isAfter(mob, stage));
				if (Compat.id(mob.getType()).equals("husk")) {
					Compat.hurt(stage.level, mob, stage.player, 1);
				}
			}
		}).after(5, stage -> {
			for (Mob mob : stage.mobs()) {
				boolean husk = Compat.id(mob.getType()).equals("husk");
				stage.equal(Compat.id(mob.getType()) + (husk ? " that was hit again" : "") + " is angry", husk, isAfter(mob, stage));
			}
		}).after(95, stage -> {
			stage.equal("mobs", 2, stage.mobs().size());
			for (Mob mob : stage.mobs()) {
				stage.equal(Compat.id(mob.getType()) + "'s eyes", mob.getAttributeBaseValue(Attributes.FOLLOW_RANGE), mob.getAttributeValue(Attributes.FOLLOW_RANGE));
				spot(mob, stage);
			}
		}).after(3, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check(Compat.id(mob.getType()) + " sees the player when the cloud is gone", isAfter(mob, stage));
			}
		});
	}

	/** What happens when a mob sees the player. Fake ones go unnoticed. */
	private static void spot(Mob mob, Stage stage) {
		mob.setTarget(stage.player);
		mob.getBrain().setMemory(MemoryModuleType.ATTACK_TARGET, stage.player);
	}

	private static boolean isAfter(Mob mob, Stage stage) {
		return mob.getTarget() == stage.player
			|| mob.getBrain().isMemoryValue(MemoryModuleType.ATTACK_TARGET, stage.player);
	}

	/** Puts the player under water. */
	private static void dive(Stage stage) {
		stage.set(stage.at(0, 0, 0), "water");
		stage.set(stage.at(0, 1, 0), "water");
		// Fake players don't tick, and that's when a player notices the water.
		stage.player.baseTick();
	}

	/** Both names of the rule, the one that this version doesn't know does nothing. */
	private static void gameRule(Stage stage, boolean weatherChanges) {
		command(stage, "gamerule doWeatherCycle " + weatherChanges);
		command(stage, "gamerule advance_weather " + weatherChanges);
	}

	private static void command(Stage stage, String command) {
		var server = stage.level.getServer();
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
	}
}

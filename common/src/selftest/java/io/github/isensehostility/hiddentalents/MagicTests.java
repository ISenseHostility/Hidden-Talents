package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import java.util.UUID;

import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.stats.Stats;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

final class MagicTests {
	private MagicTests() {
	}

	static void register() {
		dragonEgg();
		netherStar();
		dragonBreath();
		shulkerShell();
		poppedChorusFruit();
		phantomMembrane();
	}

	private static void dragonEgg() {
		test("dragon_egg.breath", stage -> {
			BlockPos egg = stage.at(0, 0, 2);
			stage.set(egg, "dragon_egg");
			stage.hold("glass_bottle", 3);
			stage.useOn(egg);
			stage.equal("bottles left", 2, stage.count("glass_bottle"));
			stage.equal("dragon's breath", 1, stage.count("dragon_breath"));
			stage.equal("the egg stays", "dragon_egg", stage.block(egg));
			stage.useOn(egg);
			stage.equal("message", "Not ready yet: 1:00 left", stage.message());
			stage.equal("dragon's breath while it rests", 1, stage.count("dragon_breath"));
			stage.equal("bottles left while it rests", 2, stage.count("glass_bottle"));
			stage.equal("the egg stays while it rests", "dragon_egg", stage.block(egg));
			stage.hold("stick", 1);
			stage.useOn(egg);
			stage.check("a stick makes it jump like always", !stage.block(egg).equals("dragon_egg"));
		});

		test("dragon_egg.breath", stage -> {
			stage.set(stage.at(0, 0, 2), "dragon_egg");
			stage.player.getAbilities().instabuild = true;
			stage.hold("glass_bottle", 1);
			stage.useOn(stage.at(0, 0, 2));
			stage.equal("bottles left in creative mode", 1, stage.count("glass_bottle"));
			stage.equal("dragon's breath in creative mode", 1, stage.count("dragon_breath"));
		});

		test("dragon_egg.breath", stage -> {
			// Holding the button down with the last bottle must not make the egg jump away.
			BlockPos egg = stage.at(0, 0, 2);
			stage.set(egg, "dragon_egg");
			stage.carry("dragon_breath", 1);
			stage.hold("glass_bottle", 1);
			stage.useOn(egg);
			stage.useOn(egg);
			stage.equal("the egg stays", "dragon_egg", stage.block(egg));
			stage.equal("message", "Not ready yet: 1:00 left", stage.message());
			stage.equal("bottles left", 0, stage.count("glass_bottle"));
			stage.equal("dragon's breath", 2, stage.count("dragon_breath"));
			HiddenTalents.serverStopped();
			stage.hold("dragon_breath", 1);
			stage.useOn(egg);
			stage.equal("message with a full bottle", "The egg needs an empty bottle", stage.message());
			stage.equal("the egg stays with a full bottle", "dragon_egg", stage.block(egg));
			stage.equal("dragon's breath in the end", 2, stage.count("dragon_breath"));
		});

		test("dragon_egg.roar", stage -> {
			BlockPos egg = stage.at(0, 0, -8);
			stage.set(egg, "dragon_egg");
			Mob near = stage.summon("creeper", 0, 0, 2);
			Mob far = stage.summon("spider", 0, 0, 15);
			Mob tooFar = stage.summon("spider", 0, 0, 18);
			Mob cow = stage.summon("cow", 2, 0, 2);
			Mob wither = stage.summon("wither", -3, 0, 2);
			stage.hold(ItemStack.EMPTY);
			stage.sneak(true);
			stage.useOn(egg);
			for (Mob monster : new Mob[] {near, far}) {
				stage.check("glows", stage.has(monster, "glowing", 1));
				stage.equal("glows for", 400, ticks(monster, "glowing"));
				stage.check("is weak", stage.has(monster, "weakness", 1));
				stage.equal("is weak for", 400, ticks(monster, "weakness"));
			}
			for (Mob other : new Mob[] {tooFar, cow, wither}) {
				stage.check(Compat.id(other.getType()) + " doesn't care", !Compat.hasEffect(other, "glowing") && !Compat.hasEffect(other, "weakness"));
			}
			Compat.removeEffect(near, "glowing");
			stage.useOn(egg);
			stage.check("has to rest", !Compat.hasEffect(near, "glowing"));
			stage.equal("message", "Not ready yet: 1:00 left", stage.message());
			stage.equal("the egg stays", "dragon_egg", stage.block(egg));
			stage.sneak(false);
			stage.useOn(egg);
			stage.check("jumps like always without sneaking", !stage.block(egg).equals("dragon_egg"));
		});

		test("dragon_egg.roar", stage -> {
			BlockPos egg = stage.at(0, 0, 2);
			stage.set(egg, "dragon_egg");
			stage.summon("cow", 0, 0, 4);
			stage.hold(ItemStack.EMPTY);
			stage.sneak(true);
			stage.useOn(egg);
			stage.equal("message", "There are no monsters around to roar at", stage.message());
			Mob zombie = stage.summon("zombie", 0, 0, 5);
			stage.useOn(egg);
			stage.check("needed no rest after nothing", Compat.hasEffect(zombie, "glowing"));
		});

		test("dragon_egg.void_rescue", stage -> {
			stage.carry("dragon_egg", 1);
			Vec3 start = stage.player.position();
			stage.passive();
			fall(stage, 7.5);
			stage.passive();
			stage.equal("7 blocks below the world", bottom(stage) - 7.5, stage.player.getY());
			stage.equal("message", "", stage.message());
			fall(stage, 8);
			stage.passive();
			stage.equal("8 blocks below the world", start, stage.player.position());
			stage.equal("fallen", 0.0, (double) stage.player.fallDistance);
			stage.equal("message after the rescue", "The dragon egg took you back", stage.message());
			stage.equal("eggs left", 1, stage.count("dragon_egg"));
			stage.forgetMessage();
			stage.player.setOnGround(true);
			stage.passive();
			stage.equal("message while it rests", "", stage.message());
			fall(stage, 20);
			stage.passive();
			stage.equal("falling again", bottom(stage) - 20, stage.player.getY());
			stage.equal("message while falling again", "Not ready yet: 10:00 left", stage.message());
		});

		test("dragon_egg.void_rescue", stage -> {
			stage.passive();
			fall(stage, 20);
			stage.passive();
			stage.equal("without an egg", bottom(stage) - 20, stage.player.getY());
			stage.carry("dragon_egg", 1);
			stage.passive();
			stage.equal("without having stood anywhere", bottom(stage) - 20, stage.player.getY());
			stage.equal("message", "The dragon egg finds no safe place to take you back to", stage.message());
			stand(stage, 0);
			stage.passive();
			fall(stage, 20);
			stage.player.getAbilities().flying = true;
			stage.passive();
			stage.equal("flying", bottom(stage) - 20, stage.player.getY());
			stage.player.getAbilities().flying = false;
			stage.passive();
			stage.equal("not flying", stage.at(0, 0, 0), stage.player.blockPosition());
		});

		test("dragon_egg.void_rescue", stage -> {
			stage.carry("dragon_egg", 1);
			stage.passive();
			fall(stage, 47);
			stage.player.startFallFlying();
			stage.passive();
			stage.equal("gliding, 47 blocks below the world", bottom(stage) - 47, stage.player.getY());
			fall(stage, 48);
			stage.passive();
			stage.equal("gliding, 48 blocks below the world", stage.at(0, 0, 0), stage.player.blockPosition());
		});

		// A walk from the middle to the edge, where places are remembered every 4 blocks. Then something happens to the one in between.
		for (String trouble : new String[] {"nothing", "stone", "magma_block", "air"}) {
			test("dragon_egg.void_rescue", stage -> {
				stage.carry("dragon_egg", 1);
				for (int x = 0; x <= 8; x++) {
					stand(stage, x);
					stage.passive();
				}
				if (!trouble.equals("nothing")) {
					stage.set(stage.at(4, trouble.equals("stone") ? 0 : -1, 0), trouble);
				}
				fall(stage, 10);
				stage.passive();
				stage.equal("after " + trouble + " got in the way", stage.at(trouble.equals("nothing") ? 4 : 0, 0, 0), stage.player.blockPosition());
			});
		}
	}

	private static void netherStar() {
		test("nether_star.starlight", stage -> {
			Mob zombie = stage.summon("zombie", 0, 0, 15);
			Mob tooFar = stage.summon("zombie", 0, 0, 17);
			Mob cow = stage.summon("cow", 0, 0, 3);
			Mob creeper = stage.summon("creeper", 0, 0, 5);
			Mob wither = stage.summon("wither", 0, 0, -5);
			stage.hold("nether_star", 1);
			stage.use();
			stage.equal("the zombie burns for", 160, zombie.getRemainingFireTicks());
			for (Mob other : new Mob[] {tooFar, cow, creeper, wither}) {
				stage.check(Compat.id(other.getType()) + " doesn't burn", other.getRemainingFireTicks() <= 0);
			}
			stage.equal("left", 1, stage.count("nether_star"));
			zombie.clearFire();
			stage.use();
			stage.check("has to rest", zombie.getRemainingFireTicks() <= 0);
			stage.equal("message", "Not ready yet: 45 s left", stage.message());
		});

		test("nether_star.starlight", stage -> {
			stage.summon("wither_skeleton", 0, 0, 3);
			stage.hold("nether_star", 1);
			stage.use();
			stage.equal("message", "There are no undead around that would burn", stage.message());
			Mob skeleton = stage.summon("skeleton", 0, 0, 5);
			stage.use();
			stage.check("needed no rest after nothing", skeleton.getRemainingFireTicks() > 0);
		});

		test("nether_star.recharge", stage -> {
			BlockPos full = stage.at(0, 0, 2);
			BlockPos anchor = stage.at(2, 0, 2);
			BlockPos another = stage.at(-2, 0, 2);
			stage.set(full, Compat.block("respawn_anchor").defaultBlockState().setValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES, 4));
			stage.set(anchor, "respawn_anchor");
			stage.set(another, Compat.block("respawn_anchor").defaultBlockState().setValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES, 1));
			stage.hold("nether_star", 1);
			// This isn't the Nether: if we didn't take the click, everything here would be gone now.
			stage.useOn(full);
			stage.equal("message", "This anchor is fully charged already", stage.message());
			stage.equal("the full one stays", "respawn_anchor", stage.block(full));
			stage.useOn(anchor);
			stage.equal("charges", 4, stage.state(anchor).getValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES));
			stage.equal("left", 1, stage.count("nether_star"));
			stage.forgetMessage();
			stage.useOn(another);
			stage.equal("message while it rests", "Not ready yet: 10:00 left", stage.message());
			stage.equal("charges of another one", 1, stage.state(another).getValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES));
		});

		test("nether_star.wither_ward", stage -> {
			stage.hold("nether_star", 1);
			Act.effect(stage.player, "wither", 10, 2);
			Act.effect(stage.player, "poison", 10, 1);
			stage.passive();
			stage.check("the main hand doesn't count", Compat.hasEffect(stage.player, "wither"));
			stage.offhand("nether_star");
			stage.passive();
			stage.check("no wither", !Compat.hasEffect(stage.player, "wither"));
			stage.check("still poisoned", Compat.hasEffect(stage.player, "poison"));
		});
	}

	private static void dragonBreath() {
		test("dragon_breath.exhale", stage -> {
			Mob theirs = stage.summon("cow", 1, 0, 3);
			Mob wild = stage.summon("cow", -1, 0, 3);
			stage.protectEast(1);
			stage.hold("dragon_breath", 1);
			stage.use();
			stage.check("a cow on protected land isn't hurt", theirs.getHealth() == theirs.getMaxHealth());
			stage.check("one outside is", wild.getHealth() < wild.getMaxHealth());
		});

		test("dragon_breath.exhale", stage -> {
			stage.summon("iron_golem", 0, 0, 3);
			stage.summon("iron_golem", 0, 0, -3);
			stage.summon("iron_golem", 0, 0, 7);
			((TamableAnimal) stage.summon("wolf", 1, 0, 3)).tame(stage.player);
			stage.hold("dragon_breath", 5);
			stage.use();
			stage.use();
			stage.equal("left", 4, stage.count("dragon_breath"));
			stage.equal("bottles", 1, stage.count("glass_bottle"));
			stage.equal("message", "Not ready yet: 6 s left", stage.message());
		}).after(30, stage -> {
			for (Mob mob : stage.mobs()) {
				boolean inside = mob.distanceTo(stage.player) < 4 && mob.getZ() > stage.player.getZ() && !(mob instanceof TamableAnimal);
				stage.equal(Compat.id(mob.getType()) + " at " + mob.position() + " was hurt after 1.5 seconds", inside ? 4F : 0F, mob.getMaxHealth() - mob.getHealth());
			}
		}).after(95, stage -> {
			stage.check("still there", stage.mobs().size() == 4);
			for (Mob mob : stage.mobs()) {
				boolean inside = mob.distanceTo(stage.player) < 4 && mob.getZ() > stage.player.getZ() && !(mob instanceof TamableAnimal);
				stage.equal(Compat.id(mob.getType()) + " at " + mob.position() + " was hurt after 6 seconds", inside ? 12F : 0F, mob.getMaxHealth() - mob.getHealth());
			}
			stage.use();
			stage.equal("left after the second time", 3, stage.count("dragon_breath"));
		});

		test("dragon_breath.chorus_youth", stage -> {
			BlockPos old = stage.at(0, 0, 2);
			BlockPos growing = stage.at(2, 0, 2);
			stage.set(old.below(), "end_stone");
			stage.set(growing.below(), "end_stone");
			stage.set(old, Compat.block("chorus_flower").defaultBlockState().setValue(BlockStateProperties.AGE_5, 5));
			stage.set(growing, Compat.block("chorus_flower").defaultBlockState().setValue(BlockStateProperties.AGE_5, 3));
			stage.hold("dragon_breath", 5);
			stage.useOn(growing);
			stage.equal("age of one that grows", 3, stage.state(growing).getValue(BlockStateProperties.AGE_5));
			stage.equal("message", "This chorus flower is still growing", stage.message());
			stage.equal("left", 5, stage.count("dragon_breath"));
			stage.useOn(old);
			stage.equal("age", 0, stage.state(old).getValue(BlockStateProperties.AGE_5));
			stage.forgetMessage();
			stage.useOn(old);
			stage.equal("message in the end", "This chorus flower is still growing", stage.message());
			stage.equal("left in the end", 4, stage.count("dragon_breath"));
			stage.equal("bottles", 1, stage.count("glass_bottle"));
		});
	}

	private static void shulkerShell() {
		test("shulker_shell.float", stage -> {
			stage.hold("shulker_shell", 1);
			stage.use();
			stage.check("Levitation III", stage.has(stage.player, "levitation", 3));
			stage.equal("levitates for", 60, ticks(stage.player, "levitation"));
			stage.check("Slow Falling", stage.has(stage.player, "slow_falling", 1));
			stage.equal("falls slowly for", 360, ticks(stage.player, "slow_falling"));
			stage.equal("left", 1, stage.count("shulker_shell"));
			Compat.removeEffect(stage.player, "levitation");
			stage.use();
			stage.check("has to rest", !Compat.hasEffect(stage.player, "levitation"));
			stage.equal("message", "Not ready yet: 30 s left", stage.message());
		});

		test("shulker_shell.uplift", stage -> {
			Mob wither = stage.summon("wither", 0, 0, 4);
			TamableAnimal wolf = (TamableAnimal) stage.summon("wolf", 3, 0, 2);
			wolf.tame(stage.player);
			Mob cow = stage.summon("cow", 0, 0, 2);
			stage.hold("shulker_shell", 1);
			stage.useOn(wither);
			stage.check("not a wither", !Compat.hasEffect(wither, "levitation"));
			stage.equal("message", "Wither won't budge", stage.message());
			stage.useOn(wolf);
			stage.check("not an own pet", !Compat.hasEffect(wolf, "levitation"));
			stage.useOn(cow);
			stage.check("Levitation", stage.has(cow, "levitation", 1));
			stage.equal("levitates for", 100, ticks(cow, "levitation"));
			stage.equal("left", 1, stage.count("shulker_shell"));
			// The button is still down, and the cow is out of the way.
			stage.use();
			stage.check("the player stays on the ground", !Compat.hasEffect(stage.player, "levitation"));
			Mob pig = stage.summon("pig", -2, 0, 2);
			stage.forgetMessage();
			stage.useOn(pig);
			stage.check("has to rest", !Compat.hasEffect(pig, "levitation"));
			stage.equal("message while it rests", "Not ready yet: 5 s left", stage.message());
		}).after(101, stage -> {
			Mob sheep = stage.summon("sheep", -2, 0, 4);
			stage.useOn(sheep);
			stage.check("ready again", Compat.hasEffect(sheep, "levitation"));
		});

		for (String talent : new String[] {"shulker_shell.uplift", "popped_chorus_fruit.scatter"}) {
			test(talent, stage -> {
				// Clients don't know whose horse it is, so nobody's tame horse may be ours, or else its owner couldn't mount it.
				Mob horse = stage.summon("horse", 0, 0, 2);
				MagicTestCompat.tameHorse(horse);
				Vec3 from = horse.position();
				stage.hold(talent.substring(0, talent.indexOf('.')), 5);
				ItemStack held = stage.player.getMainHandItem();
				stage.useOn(horse);
				stage.check("a tame horse isn't lifted", !Compat.hasEffect(horse, "levitation"));
				stage.equal("a tame horse stays", from, horse.position());
				stage.equal("message for a tame horse", "", stage.message());
				stage.player.stopRiding();

				TamableAnimal wolf = (TamableAnimal) stage.summon("wolf", 3, 0, 2);
				wolf.tame(FakePlayers.create(stage.level, new GameProfile(UUID.randomUUID(), "Stranger")));
				from = wolf.position();
				stage.useOn(wolf);
				stage.check("somebody else's pet isn't lifted", !Compat.hasEffect(wolf, "levitation"));
				stage.equal("somebody else's pet stays", from, wolf.position());
				stage.equal("message for somebody else's pet", "Wolf won't budge", stage.message());
				stage.equal("left", 5, held.getCount());

				Mob camel = stage.summon("camel", -3, 0, 3);
				from = camel.position();
				stage.useOn(camel);
				stage.check("camels belong to nobody", Compat.hasEffect(camel, "levitation") || !camel.position().equals(from));
			});
		}

		test("shulker_shell.shell_up", stage -> {
			stage.hold("shulker_shell", 1);
			stage.sneak(true);
			stage.passive();
			stage.check("the main hand doesn't count", !Compat.hasEffect(stage.player, "resistance"));
			stage.offhand("shulker_shell");
			stage.sneak(false);
			stage.passive();
			stage.check("not while standing", !Compat.hasEffect(stage.player, "resistance"));
			stage.sneak(true);
			stage.passive();
			stage.check("Resistance II", stage.has(stage.player, "resistance", 2));
			int left = ticks(stage.player, "resistance");
			stage.check("gone a second after standing up, not " + left, left > 5 && left <= 20);
		});
	}

	private static void poppedChorusFruit() {
		test("popped_chorus_fruit.blink", stage -> {
			stage.player.fallDistance = 9;
			Vec3 start = stage.player.position();
			stage.hold("popped_chorus_fruit", 5);
			stage.use();
			stage.check("8 blocks ahead, not " + stage.player.position().subtract(start), stage.player.position().distanceTo(start.add(0, 0, 8)) < 0.01);
			stage.equal("fallen", 0.0, (double) stage.player.fallDistance);
			stage.equal("left", 4, stage.count("popped_chorus_fruit"));
			stage.look(180, 0);
			stage.use();
			stage.equal("left while it rests", 4, stage.count("popped_chorus_fruit"));
			stage.equal("message", "Not ready yet: 1 s left", stage.message());
		}).after(21, stage -> {
			stage.use();
			stage.equal("back again", stage.at(0, 0, 0), stage.player.blockPosition());
			stage.equal("left in the end", 3, stage.count("popped_chorus_fruit"));
		});

		test("popped_chorus_fruit.blink", stage -> {
			wall(stage, 4);
			// Not even with a window to look through.
			stage.set(stage.at(0, 1, 4), "air");
			stage.hold("popped_chorus_fruit", 5);
			stage.use();
			double z = stage.player.getZ() - stage.at(0, 0, 0).getZ();
			stage.check("stops at the wall, not at " + z, z > 3.4 && z < 3.71);
			stage.equal("left", 4, stage.count("popped_chorus_fruit"));
		}).after(21, stage -> {
			Vec3 before = stage.player.position();
			stage.use();
			stage.equal("stays in front of the wall", before, stage.player.position());
			stage.equal("message", "There's no room to blink there", stage.message());
			stage.look(0, 90);
			stage.use();
			stage.equal("stays on the floor", before, stage.player.position());
			stage.equal("left for nothing", 4, stage.count("popped_chorus_fruit"));
			// Needs no rest after that. Straight up is free.
			stage.look(0, -90);
			stage.use();
			stage.check("up", stage.player.position().distanceTo(before.add(0, 8, 0)) < 0.01);
		});

		test("popped_chorus_fruit.blink", stage -> {
			for (int x = -1; x <= 1; x++) {
				for (int z = 3; z <= 8; z++) {
					stage.set(stage.at(x, 0, z), "stone");
				}
			}
			stage.hold("popped_chorus_fruit", 5);
			stage.use();
			stage.check("onto a step, not to " + stage.player.position(), stage.player.position().distanceTo(Vec3.atBottomCenterOf(stage.at(0, 1, 8))) < 0.01);
		}).after(21, stage -> {
			stage.player.setPos(Vec3.atBottomCenterOf(stage.at(0, 0, -6)));
			// The view meets the floor about 3 blocks ahead.
			stage.look(0, 28);
			stage.use();
			stage.equal("to the ground", stage.at(0, 0, -3), stage.player.blockPosition());
		}).after(21, stage -> {
			// Lava at the end of the way: better not end up in there.
			stage.player.setPos(Vec3.atBottomCenterOf(stage.at(0, 0, 0)));
			for (int y = 0; y <= 3; y++) {
				for (int z = 1; z <= 8; z++) {
					stage.set(stage.at(0, y, z), z < 6 ? "air" : z < 8 ? "lava" : "stone");
				}
			}
			stage.look(0, 0);
			stage.use();
			stage.check("before the lava, not at " + stage.player.position(), stage.player.getZ() < stage.at(0, 0, 6).getZ() && stage.player.getZ() > stage.at(0, 0, 5).getZ());
		}).after(21, stage -> {
			double top = bottom(stage) + stage.level.dimensionType().height();
			stage.player.setPos(stage.player.getX(), top - 4, stage.player.getZ());
			stage.look(0, -90);
			stage.use();
			stage.check("not above the world, at " + (stage.player.getY() - top), stage.player.getY() > top - 1 && stage.player.getY() < top);
		});

		test("popped_chorus_fruit.scatter", stage -> {
			stage.hold("popped_chorus_fruit", 20);
			for (int i = 0; i < 10; i++) {
				Mob cow = stage.summon("cow", 0, 0, 2);
				Vec3 from = cow.position();
				stage.useOn(cow);
				double distance = cow.position().distanceTo(from);
				stage.check("away, but not " + distance + " blocks", distance >= 4 && distance <= 16);
				stage.check("on the floor and not at " + cow.position(), cow.getY() == from.y && !stage.level.noCollision(cow, cow.getBoundingBox().move(0, -0.1, 0)));
				stage.check("not in something", stage.level.noCollision(cow));
			}
			stage.equal("left", 10, stage.count("popped_chorus_fruit"));
			for (String type : new String[] {"wither", "wolf"}) {
				Mob mob = stage.summon(type, 0, 0, 3);
				Vec3 from = mob.position();
				if (mob instanceof TamableAnimal pet) {
					pet.tame(stage.player);
				}
				stage.useOn(mob);
				stage.equal(type + " stays", from, mob.position());
			}
			stage.equal("message", "Wither won't budge", stage.message());
			stage.equal("left in the end", 10, stage.count("popped_chorus_fruit"));
		});

		test("popped_chorus_fruit.scatter", stage -> {
			Mob cow = stage.summon("cow", 0, 0, 2);
			Vec3 here = stage.player.position();
			stage.hold("popped_chorus_fruit", 5);
			stage.useOn(cow);
			// The button is still down, and the cow is out of the way.
			stage.use();
			stage.equal("the player stays", here, stage.player.position());
			stage.equal("left", 4, stage.count("popped_chorus_fruit"));
		}).after(21, stage -> {
			stage.use();
			stage.equal("left after blinking a second later", 3, stage.count("popped_chorus_fruit"));
		});

		for (String talent : new String[] {"popped_chorus_fruit.scatter", "shulker_shell.uplift", "glow_ink_sac.splat"}) {
			test(talent, stage -> {
				String item = talent.substring(0, talent.indexOf('.'));
				Mob allay = stage.summon("allay", 0, 0, 2);
				Vec3 here = allay.position();
				stage.hold(item, 5);
				stage.useOn(allay);
				stage.equal("in the hand of the allay", item, Compat.id(allay.getMainHandItem().getItem()));
				stage.equal("it stays", here, allay.position());
				stage.check("without an effect", !Compat.hasEffect(allay, "levitation"));
			});
		}

		test("popped_chorus_fruit.scatter", stage -> {
			BlockPos bed = stage.at(0, 0, 3);
			stage.set(bed, "red_bed");
			LivingEntity villager = (LivingEntity) stage.spawn("villager", 0, 0, 3);
			villager.setPose(Pose.SLEEPING);
			villager.setSleepingPos(bed);
			stage.hold("popped_chorus_fruit", 5);
			stage.useOn(villager);
			stage.check("awake", !villager.isSleeping());
		}).after(3, stage -> {
			double distance = stage.mobs().get(0).position().distanceTo(stage.middle(0, 0, 3));
			stage.check("not back in bed, " + distance + " blocks away", distance > 3);
			stage.equal("left", 4, stage.count("popped_chorus_fruit"));
		});

		test("popped_chorus_fruit.scatter", stage -> {
			// Nothing but magma and holes around.
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-8, -1, -8), stage.at(8, -1, 8))) {
				boolean near = Math.abs(pos.getX() - stage.at(0, 0, 0).getX()) < 2 && Math.abs(pos.getZ() - stage.at(0, 0, 0).getZ()) < 2;
				stage.set(pos, near ? "stone" : pos.getX() % 2 == 0 ? "magma_block" : "air");
			}
			Mob cow = stage.summon("cow", 0, 0, 1);
			Vec3 from = cow.position();
			stage.hold("popped_chorus_fruit", 5);
			stage.useOn(cow);
			stage.equal("stays", from, cow.position());
			stage.equal("message", "There's no room for it anywhere nearby", stage.message());
			stage.equal("left", 5, stage.count("popped_chorus_fruit"));
			// Portals everywhere aren't any better.
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-8, -1, -8), stage.at(8, -1, 8))) {
				boolean near = Math.abs(pos.getX() - stage.at(0, 0, 0).getX()) < 2 && Math.abs(pos.getZ() - stage.at(0, 0, 0).getZ()) < 2;
				stage.set(pos, "stone");
				if (!near) {
					stage.set(pos.above(), "end_portal");
				}
			}
			stage.forgetMessage();
			stage.useOn(cow);
			stage.equal("stays out of portals", from, cow.position());
			stage.equal("message among portals", "There's no room for it anywhere nearby", stage.message());
		});
	}

	private static void phantomMembrane() {
		test("phantom_membrane.parachute", stage -> {
			awake(stage, 72000);
			stage.player.setOnGround(false);
			stage.player.fallDistance = 5;
			stage.sneak(true);
			stage.hold("phantom_membrane", 5);
			stage.use();
			stage.use();
			stage.check("also while sneaking", Compat.hasEffect(stage.player, "slow_falling"));
			stage.equal("and nothing else, even with the button held down", 72000, awake(stage));
			stage.equal("left", 4, stage.count("phantom_membrane"));
			stage.player.setOnGround(true);
			stage.use();
			stage.equal("awake for, back on the ground", 0, awake(stage));
		});

		test("phantom_membrane.parachute", stage -> {
			stage.hold("phantom_membrane", 5);
			stage.player.fallDistance = 5;
			stage.use();
			stage.check("not on the ground", !Compat.hasEffect(stage.player, "slow_falling"));
			stage.player.setOnGround(false);
			stage.player.fallDistance = 2;
			stage.use();
			stage.check("not in a jump", !Compat.hasEffect(stage.player, "slow_falling"));
			stage.equal("left for nothing", 5, stage.count("phantom_membrane"));
			stage.player.fallDistance = 5;
			stage.use();
			stage.check("Slow Falling", stage.has(stage.player, "slow_falling", 1));
			stage.equal("falls slowly for", 200, ticks(stage.player, "slow_falling"));
			stage.equal("fallen", 0.0, (double) stage.player.fallDistance);
			stage.player.fallDistance = 5;
			stage.use();
			stage.equal("left", 4, stage.count("phantom_membrane"));
		});

		test("phantom_membrane.sleepless", stage -> {
			awake(stage, 72000);
			stage.hold("phantom_membrane", 5);
			stage.use();
			stage.equal("awake for, without sneaking", 72000, awake(stage));
			stage.sneak(true);
			stage.use();
			stage.equal("awake for", 0, awake(stage));
			stage.equal("message", "You feel as if you just slept", stage.message());
			awake(stage, 100);
			stage.use();
			stage.equal("awake for, using it too early", 100, awake(stage));
			stage.equal("message when using it too early", "You feel well rested already", stage.message());
			stage.equal("left", 4, stage.count("phantom_membrane"));
			stage.check("no parachute", !Compat.hasEffect(stage.player, "slow_falling"));
		});
	}

	// ---- helpers

	/** How long an effect still lasts. */
	private static int ticks(LivingEntity who, String effect) {
		return who.getActiveEffects().stream()
			.filter(active -> active.getDescriptionId().equals("effect.minecraft." + effect))
			.mapToInt(MobEffectInstance::getDuration)
			.findFirst().orElse(0);
	}

	private static double bottom(Stage stage) {
		return stage.level.dimensionType().minY();
	}

	/** Puts the player this far below the world. */
	private static void fall(Stage stage, double below) {
		Vec3 at = stage.player.position();
		stage.player.setPos(at.x, bottom(stage) - below, at.z);
		stage.player.setOnGround(false);
		stage.player.fallDistance = 250;
	}

	private static void stand(Stage stage, int x) {
		stage.player.setPos(Vec3.atBottomCenterOf(stage.at(x, 0, 0)));
		stage.player.setOnGround(true);
	}

	/** Four blocks high, from one side of the floor to the other. */
	private static void wall(Stage stage, int z) {
		for (int x = -8; x <= 8; x++) {
			for (int y = 0; y < 4; y++) {
				stage.set(stage.at(x, y, z), "stone");
			}
		}
	}

	private static int awake(Stage stage) {
		return stage.player.getStats().getValue(Stats.CUSTOM.get(Stats.TIME_SINCE_REST));
	}

	private static void awake(Stage stage, int ticks) {
		stage.player.getStats().setValue(stage.player, Stats.CUSTOM.get(Stats.TIME_SINCE_REST), ticks);
	}
}

package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.air;
import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.carry;
import static io.github.isensehostility.hiddentalents.Talents.entity;
import static io.github.isensehostility.hiddentalents.Talents.offhand;
import static io.github.isensehostility.hiddentalents.Talents.onBlock;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceKey;
import net.minecraft.stats.Stats;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** What dragons, withers, shulkers and phantoms leave behind, and popped chorus fruit. */
final class MagicTalents {
	/** Where someone who carries a dragon egg stood in a dimension. */
	private record Trail(UUID player, ResourceKey<Level> dimension) {
	}

	/** Besides fire and lava. Portals would take you further than you wanted to go. */
	private static final Set<String> HARMFUL = Set.of(
		"magma_block", "campfire", "soul_campfire", "cactus", "sweet_berry_bush", "wither_rose", "powder_snow",
		"nether_portal", "end_portal", "end_gateway");
	/** The latest place first, and then a few older ones in case that one is gone. */
	private static final Map<Trail, List<Vec3>> TRAILS = new HashMap<>();

	private MagicTalents() {
	}

	static void register() {
		dragonEgg();
		netherStar();
		dragonBreath();
		shulkerShell();
		poppedChorusFruit();
		phantomMembrane();
	}

	/** For when the server stops. */
	static void clear() {
		TRAILS.clear();
	}

	private static void dragonEgg() {
		onBlock("dragon_egg", "breath")
			// A full bottle is ours as well: that's what the last one turns into, and the egg would jump away if the button is still down.
			.when(act -> act.holds("glass_bottle", "dragon_breath"))
			.rest(60)
			.does(act -> {
				if (act.holds("dragon_breath")) {
					act.say("egg_needs_empty_bottle", "The egg needs an empty bottle");
					return false;
				}
				Vec3 egg = Vec3.atCenterOf(act.pos());
				ItemStack breath = Compat.stack("dragon_breath", 1);
				act.consume();
				if (act.stack.isEmpty()) {
					act.player.setItemInHand(act.hand, breath);
				} else {
					act.give(breath);
				}
				act.soundAt(egg, "item.bottle.fill_dragonbreath", 1, 1);
				MagicCompat.dragonBreath(act.server(), egg, 20, 0.4, 0.01);
				return true;
			});

		onBlock("dragon_egg", "roar")
			.sneaking()
			.when(Act::emptyHand)
			.rest(60)
			.does(act -> {
				Vec3 egg = Vec3.atCenterOf(act.pos());
				List<Mob> monsters = act.targetsAround(egg, 24).stream().filter(Enemy.class::isInstance).toList();
				if (monsters.isEmpty()) {
					act.say("no_monsters", "There are no monsters around to roar at");
					return false;
				}
				for (Mob monster : monsters) {
					Act.effect(monster, "glowing", 20, 1);
					Act.effect(monster, "weakness", 20, 1);
				}
				act.soundAt(egg, "entity.ender_dragon.growl", 2, 1);
				MagicCompat.dragonBreath(act.server(), egg, 60, 0.6, 0.1);
				return true;
			});

		carry("dragon_egg", "void_rescue")
			.every(2)
			.when(MagicTalents::isFallingIntoVoid)
			.rest(10 * 60)
			.does(act -> {
				Vec3 place = wayBack(act);
				if (place == null) {
					act.say("no_way_back", "The dragon egg finds no safe place to take you back to");
					return false;
				}
				Compat.teleport(act.serverPlayer(), act.server(), place);
				act.player.resetFallDistance();
				act.soundAt(place, "entity.enderman.teleport", 1, 0.5F);
				act.particles("reverse_portal", place.add(0, 1, 0), 60, 0.4, 0.1);
				act.say("void_rescued", "The dragon egg took you back");
				return true;
			})
			.otherwise(MagicTalents::rememberPlace);
	}

	private static void netherStar() {
		air("nether_star", "starlight")
			.rest(45)
			.does(act -> {
				List<Mob> undead = act.targetsAround(act.player.position(), 16).stream()
					.filter(mob -> Compat.isUndead(mob) && !mob.fireImmune())
					.toList();
				if (undead.isEmpty()) {
					act.say("no_undead", "There are no undead around that would burn");
					return false;
				}
				for (Mob mob : undead) {
					Compat.ignite(mob, 8);
					act.particles("end_rod", mob.getEyePosition(), 6, 0.3, 0.05);
				}
				act.sound("entity.firework_rocket.twinkle", 2, 1);
				act.particles("end_rod", act.player.getEyePosition(), 80, 0.5, 0.4);
				return true;
			});

		// A full one is ours as well: outside of the Nether, any other click would blow it up.
		block("nether_star", "recharge")
			.when(act -> act.isBlock("respawn_anchor"))
			.rest(10 * 60)
			.does(act -> {
				if (act.state().getValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES) == 4) {
					act.say("anchor_full", "This anchor is fully charged already");
					return false;
				}
				act.level.setBlock(act.pos(), act.state().setValue(BlockStateProperties.RESPAWN_ANCHOR_CHARGES, 4), 3);
				act.soundAt(Vec3.atCenterOf(act.pos()), "block.respawn_anchor.charge", 1, 1);
				act.particles("reverse_portal", Vec3.atCenterOf(act.pos().above()), 40, 0.3, 0.05);
				return true;
			});

		offhand("nether_star", "wither_ward")
			.every(5)
			.when(act -> Compat.hasEffect(act.player, "wither"))
			.does(act -> {
				Compat.removeEffect(act.player, "wither");
				act.sound("block.amethyst_block.chime", 0.6F, 1.4F);
				act.particles("end_rod", act.player.position().add(0, 1, 0), 6, 0.3, 0.03);
				return true;
			});
	}

	private static void dragonBreath() {
		air("dragon_breath", "exhale")
			// Until the cloud is gone, so that holding the button down doesn't use up the whole stack.
			.rest(6)
			.does(act -> {
				Vec3 center = ahead(act.player, 3);
				Timeline.repeat(4, 6 * 20, () -> MagicCompat.dragonBreath(act.server(), center, 25, 1.1, 0.01));
				// Six times, once at the beginning of each second.
				Timeline.repeat(20, 5 * 20, () -> {
					for (Mob mob : act.targetsAround(center, 3)) {
						Compat.hurt(act.server(), mob, act.player, 2);
					}
				});
				act.sound("entity.ender_dragon.shoot", 0.6F, 1.2F);
				act.consumeAndReturn("glass_bottle");
				return true;
			});

		// Ours even if it is still growing: the click would breathe the bottle out otherwise.
		block("dragon_breath", "chorus_youth")
			.when(act -> act.isBlock("chorus_flower"))
			.does(act -> {
				if (act.state().getValue(BlockStateProperties.AGE_5) < 5) {
					act.say("still_growing", "This chorus flower is still growing");
					return false;
				}
				act.level.setBlock(act.pos(), act.state().setValue(BlockStateProperties.AGE_5, 0), 3);
				act.soundAt(Vec3.atCenterOf(act.pos()), "block.chorus_flower.grow", 1, 1);
				MagicCompat.dragonBreath(act.server(), Vec3.atCenterOf(act.pos()), 20, 0.4, 0.01);
				act.consumeAndReturn("glass_bottle");
				return true;
			});
	}

	private static void shulkerShell() {
		air("shulker_shell", "float")
			.rest(30)
			.does(act -> {
				// Both at once: Slow Falling does nothing until the levitation is over, and nobody ends up without it that way.
				Act.effect(act.player, "levitation", 3, 3);
				Act.effect(act.player, "slow_falling", 3 + 15, 1);
				act.sound("entity.shulker.shoot", 1, 0.8F);
				act.particles("end_rod", act.player.position(), 15, 0.3, 0.05);
				return true;
			});

		entity("shulker_shell", "uplift")
			.when(MagicTalents::isMobButNoPet)
			.rest(5)
			.does(act -> {
				if (!act.isTarget()) {
					act.say("wont_budge", "%s won't budge", act.entity().getDisplayName());
					return false;
				}
				Act.effect(act.mob(), "levitation", 5, 1);
				act.soundAt(act.entity().position(), "entity.shulker.shoot", 1, 1);
				act.particles("end_rod", act.entity().position(), 12, 0.3, 0.05);
				// It floats out of the way. If the button is still down by then, the next click would send the player up as well.
				if (Rest.left(act.player, "shulker_shell.float") < 5 * 20) {
					Rest.start(act.player, "shulker_shell.float", 5 * 20);
				}
				return true;
			});

		offhand("shulker_shell", "shell_up")
			.sneaking()
			.every(5)
			.does(act -> {
				if (Compat.effectLevel(act.player, "resistance") < 2) {
					act.sound("entity.shulker.close", 0.5F, 1);
				}
				// Short, so that it is gone soon after standing up.
				Act.aura(act.player, "resistance", 1, 2);
				return true;
			});
	}

	private static void poppedChorusFruit() {
		air("popped_chorus_fruit", "blink")
			.rest(1)
			.does(act -> {
				Vec3 from = act.player.position();
				Vec3 to = blinkTarget(act.player, 8);
				if (to == null) {
					act.say("no_room_to_blink", "There's no room to blink there");
					return false;
				}
				blinkEffects(act, from);
				Compat.teleport(act.serverPlayer(), act.server(), to);
				act.player.resetFallDistance();
				blinkEffects(act, to);
				act.consume();
				return true;
			});

		entity("popped_chorus_fruit", "scatter")
			.when(MagicTalents::isMobButNoPet)
			.does(act -> {
				if (!act.isTarget()) {
					act.say("wont_budge", "%s won't budge", act.entity().getDisplayName());
					return false;
				}
				Mob mob = act.mob();
				if (mob.isSleeping()) {
					// Or else it would be back in its bed as soon as it wakes up.
					mob.stopSleeping();
				}
				Vec3 from = mob.position();
				Vec3 to = scatterTarget(mob);
				if (to == null) {
					act.say("nowhere_to_scatter", "There's no room for it anywhere nearby");
					return false;
				}
				mob.stopRiding();
				mob.teleportTo(to.x, to.y, to.z);
				mob.resetFallDistance();
				mob.getNavigation().stop();
				blinkEffects(act, from);
				blinkEffects(act, to);
				act.consume();
				// The mob is out of the way now: if the button is still down, the next click would make the player blink.
				Rest.start(act.player, "popped_chorus_fruit.blink", 20);
				return true;
			});
	}

	private static void phantomMembrane() {
		// Goes before the other one, in case someone falls while sneaking.
		air("phantom_membrane", "parachute")
			// The server doesn't know how fast players move, but the distance only grows on the way down.
			.when(act -> !act.player.onGround() && act.player.fallDistance > 2 && !Compat.hasEffect(act.player, "slow_falling"))
			.does(act -> {
				Act.effect(act.player, "slow_falling", 10, 1);
				act.player.resetFallDistance();
				act.sound("entity.phantom.flap", 1, 1);
				act.particles("cloud", act.player.position().add(0, 2, 0), 15, 0.5, 0.02);
				act.consume();
				return true;
			});

		air("phantom_membrane", "sleepless")
			.sneaking()
			// Not while drifting down, so that holding the button down for the parachute doesn't use up a second one.
			.when(act -> act.player.onGround() || !Compat.hasEffect(act.player, "slow_falling"))
			.does(act -> {
				var stats = act.serverPlayer().getStats();
				var sinceRest = Stats.CUSTOM.get(Stats.TIME_SINCE_REST);
				if (stats.getValue(sinceRest) < 60 * 20) {
					act.say("well_rested", "You feel well rested already");
					return false;
				}
				act.player.resetStat(sinceRest);
				// Does the same without telling the scoreboards, for fake players: they ignore the line above.
				stats.setValue(act.player, sinceRest, 0);
				act.sound("entity.player.breath", 1, 0.8F);
				act.particles("cloud", act.player.getEyePosition(), 8, 0.3, 0.01);
				act.say("slept", "You feel as if you just slept");
				act.consume();
				return true;
			});
	}

	// ---- falling into the void

	private static Trail trailOf(Act act) {
		return new Trail(act.player.getUUID(), act.level.dimension());
	}

	/** It only starts to hurt 64 blocks below the world, which gives people with wings some time to turn around. */
	private static boolean isFallingIntoVoid(Act act) {
		double below = act.level.dimensionType().minY() - act.player.getY();
		return below >= (act.player.isFallFlying() ? 48 : 8) && !act.player.getAbilities().flying;
	}

	private static void rememberPlace(Act act) {
		if (act.stack.isEmpty() || !act.player.onGround()) {
			return;
		}
		Vec3 here = act.player.position();
		List<Vec3> trail = TRAILS.get(trailOf(act));
		if (trail != null && here.equals(trail.get(0)) || !isSafe(act.player, here)) {
			return;
		}
		if (trail == null) {
			// A good moment to forget the players who left.
			var players = act.server().getServer().getPlayerList();
			TRAILS.keySet().removeIf(other -> players.getPlayer(other.player) == null);
			trail = new ArrayList<>();
			TRAILS.put(trailOf(act), trail);
		}
		// The latest place moves along until it is a few blocks from the one before.
		if (trail.size() > 1 && trail.get(0).distanceToSqr(trail.get(1)) < 4 * 4) {
			trail.set(0, here);
		} else {
			trail.add(0, here);
			if (trail.size() > 8) {
				trail.remove(8);
			}
		}
	}

	/** The latest place that's still safe, or null. Rather not one at an edge, because whoever ran over it may still be running. */
	private static Vec3 wayBack(Act act) {
		List<Vec3> safe = TRAILS.getOrDefault(trailOf(act), List.of()).stream().filter(place -> isSafe(act.player, place)).toList();
		return safe.stream().filter(place -> !isAtEdge(act.level, place)).findFirst().orElse(safe.isEmpty() ? null : safe.get(0));
	}

	/** Whether one step in some direction leads to a drop of more than a block. */
	private static boolean isAtEdge(Level level, Vec3 place) {
		return Direction.Plane.HORIZONTAL.stream().anyMatch(side -> {
			Vec3 next = place.add(side.getStepX(), 0, side.getStepZ());
			return !hasSolid(level, new AABB(next.x - 0.1, next.y - 1.1, next.z - 0.1, next.x + 0.1, next.y, next.z + 0.1));
		});
	}

	// ---- where there's room

	private static boolean isSafe(Player player, Vec3 place) {
		AABB box = player.getDimensions(Pose.STANDING).makeBoundingBox(place);
		return isHarmless(player.level(), box) && hasRoom(player, box) && hasGround(player.level(), box);
	}

	/** Whether someone could be there without getting stuck. What isn't loaded counts as empty, see {@link #isHarmless}. */
	private static boolean hasRoom(Entity who, AABB box) {
		// Not quite as large, or else it would touch the blocks next to it.
		AABB inside = box.deflate(0.001);
		return who.level().getWorldBorder().isWithinBounds(inside) && who.level().noCollision(who, inside);
	}

	/** Whether nothing in there or right below burns, pricks or leads to another dimension. This also loads the place if it is far away. */
	private static boolean isHarmless(Level level, AABB box) {
		return level.getBlockStates(new AABB(box.minX, box.minY - 0.1, box.minZ, box.maxX, box.maxY, box.maxZ).deflate(0.001)).noneMatch(
			state -> state.is(BlockTags.FIRE) || state.getFluidState().is(FluidTags.LAVA) || HARMFUL.contains(Compat.id(state.getBlock())));
	}

	/** Whether there's something to stand on right below. */
	private static boolean hasGround(Level level, AABB box) {
		return hasSolid(level, new AABB(box.minX, box.minY - 0.1, box.minZ, box.maxX, box.minY, box.maxZ).deflate(0.001));
	}

	private static boolean hasSolid(Level level, AABB box) {
		// Without saying for whom, or else the top of scaffolding wouldn't count for those who are below it now.
		return level.getBlockCollisions(null, box).iterator().hasNext();
	}

	/**
	 * As far along the view as there's room all the way, or null if that's nowhere. The feet go up as far as the eyes were,
	 * so that looking at the ground or a step takes you onto it, not into it. Flames and lava are no place to end up in, but
	 * they don't stop anyone, or else nobody could get out of them this way.
	 */
	private static Vec3 blinkTarget(Player player, int distance) {
		Vec3 start = player.position();
		Vec3 look = player.getLookAngle();
		Vec3 target = null;
		boolean open = true;
		// In steps too small for getting through even the thinnest wall.
		for (int step = 1; open && step <= distance * 5; step++) {
			open = false;
			for (double up = 0; up < player.getEyeHeight(); up += 0.125) {
				Vec3 feet = start.add(look.scale(step / 5.0)).add(0, up, 0);
				AABB box = player.getBoundingBox().move(feet.subtract(start));
				if (player.level().isOutsideBuildHeight(BlockPos.containing(feet)) || !hasRoom(player, box)) {
					continue;
				}
				open = true;
				if (isHarmless(player.level(), box)) {
					target = feet;
					break;
				}
			}
		}
		return target != null && target.distanceToSqr(start) >= 1 ? target : null;
	}

	/** Some spot with ground and room, 4 to 16 blocks away, or null if there doesn't seem to be one. */
	private static Vec3 scatterTarget(Mob mob) {
		Level level = mob.level();
		RandomSource random = mob.getRandom();
		for (int attempt = 0; attempt < 200; attempt++) {
			BlockPos top = mob.blockPosition().offset(random.nextInt(33) - 16, random.nextInt(17) - 8, random.nextInt(33) - 16);
			for (int down = 0; down < 8; down++) {
				Vec3 spot = Vec3.atBottomCenterOf(top.below(down));
				AABB box = mob.getBoundingBox().move(spot.subtract(mob.position()));
				if (level.isOutsideBuildHeight(top.below(down)) || !isHarmless(level, box) || !hasRoom(mob, box)
					|| !mob.isInWater() && level.containsAnyLiquid(box)) {
					break;
				}
				double distance = spot.distanceTo(mob.position());
				if (distance >= 4 && distance <= 16 && hasGround(level, box)) {
					return spot;
				}
			}
		}
		return null;
	}

	// ---- odds and ends

	/**
	 * Mobs that don't care are ours as well, or else the click would go on to what the item does in the air. Tame horses never
	 * are, whoever they belong to: clients aren't told, so they would keep people from mounting their own.
	 */
	private static boolean isMobButNoPet(Act act) {
		return act.entity() instanceof Mob mob && !Compat.isPetOf(mob, act.player) && !Compat.isTameHorse(mob) && !act.isGift();
	}

	/** This far in front of someone's eyes, or closer if there's a block in the way. */
	private static Vec3 ahead(Player player, double distance) {
		Vec3 eyes = player.getEyePosition();
		Vec3 end = eyes.add(player.getLookAngle().scale(distance));
		return player.level().clip(new ClipContext(eyes, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getLocation();
	}

	private static void blinkEffects(Act act, Vec3 feet) {
		act.soundAt(feet, "entity.enderman.teleport", 0.7F, 1.2F);
		act.particles("portal", feet.add(0, 1, 0), 30, 0.3, 0.3);
	}
}

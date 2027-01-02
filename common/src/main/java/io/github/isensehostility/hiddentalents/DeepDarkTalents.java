package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.air;
import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.entity;
import static io.github.isensehostility.hiddentalents.Talents.offhand;
import static io.github.isensehostility.hiddentalents.Talents.onBlock;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.WeakHashMap;

import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Things from ancient cities: sculk veins, echo shards, chiseled soulshale, recovery compasses and disc fragments. */
final class DeepDarkTalents {
	/** What bottling a voice costs. Throwing the bottle gives back 3 to 11 points, so nobody gets rich this way. */
	private static final int VOICE = 12;
	/** The mobs that a sculk vein is holding right now. */
	private static final Set<Mob> SNARED = Collections.newSetFromMap(new WeakHashMap<>());

	private DeepDarkTalents() {
	}

	static void register() {
		sculkVein();
		chiseledSoulshale();
		echoShard();
		discFragment();
		recoveryCompass();
	}

	private static void sculkVein() {
		// Every shrieker, so that holding the button down after gagging one doesn't place veins around it.
		block("sculk_vein", "hush")
			.standing()
			.when(act -> act.isBlock("sculk_shrieker"))
			.does(act -> {
				if (!act.state().getValue(BlockStateProperties.CAN_SUMMON)) {
					act.say("shrieker_harmless", "This shrieker can't summon a warden");
					return false;
				}
				act.level.setBlock(act.pos(), act.state().setValue(BlockStateProperties.CAN_SUMMON, false), 3);
				act.soundAt(Vec3.atCenterOf(act.pos()), "block.sculk_vein.place", 1, 0.8F);
				act.particles("sculk_charge_pop", Vec3.atCenterOf(act.pos()), 12, 0.3, 0.02);
				act.consume();
				return true;
			});

		entity("sculk_vein", "snare")
			.hostile()
			.when(act -> act.isTarget() && !act.isGift())
			.does(act -> {
				Mob mob = act.mob();
				// Clients don't know about it, so this can't be a condition.
				if (!SNARED.add(mob)) {
					return false;
				}
				// Slowness VII stops anything that walks.
				Act.effect(mob, "slowness", 6, 7);
				// It doesn't stop what flies, jumps or gets pushed, so the vein holds on to it the way a cobweb does.
				BlockState vein = Compat.block("sculk_vein").defaultBlockState();
				long end = Timeline.now() + 6 * 20;
				Timeline.repeat(1, 6 * 20, () -> {
					if (Timeline.now() >= end) {
						SNARED.remove(mob);
					}
					mob.makeStuckInBlock(vein, new Vec3(0.05, 0.5, 0.05));
					mob.setDeltaMovement(Vec3.ZERO);
				});
				act.soundAt(mob.position(), "block.sculk_vein.place", 1, 0.6F);
				act.particles("sculk_charge_pop", mob.position().add(0, 0.3, 0), 15, 0.4, 0.02);
				act.consume();
				return true;
			});
	}

	private static void chiseledSoulshale() {
		onBlock("chiseled_soulshale", "hymn")
			.standing()
			.when(Act::emptyHand)
			.rest(60)
			.does(act -> {
				sing(act, "block.note_block.flute", 5, 6, 10, 13, 18, 15, 13, 10, 13);
				for (Player player : act.playersAround(Vec3.atCenterOf(act.pos()), 12)) {
					Act.effect(player, "regeneration", 10, 2);
					act.particles("heart", player.getEyePosition(), 4, 0.4, 0);
				}
				return true;
			});

		onBlock("chiseled_soulshale", "lullaby")
			.sneaking()
			.when(Act::emptyHand)
			.rest(60)
			.does(act -> {
				Vec3 center = Vec3.atCenterOf(act.pos());
				// Not through Act.targetsAround: wardens are among those that nothing else works on.
				List<Warden> angry = act.level.getEntitiesOfClass(Warden.class, AABB.ofSize(center, 64, 64, 64),
					warden -> warden.isAlive() && warden.distanceToSqr(center) <= 32 * 32
						&& (warden.getTarget() != null || warden.getAngerManagement().getActiveEntity().isPresent()));
				if (angry.isEmpty()) {
					act.say("wardens_calm", "There is no angry warden within 32 blocks");
					return false;
				}
				sing(act, "block.note_block.harp", 8, 15, 11, 8, 11, 6, 3);
				for (Warden warden : angry) {
					calm(warden);
					act.particles("note", warden.getEyePosition(), 6, 0.6, 1);
				}
				return true;
			});

		onBlock("chiseled_soulshale", "bottle_voice")
			.when(act -> act.holds("glass_bottle"))
			.does(act -> {
				boolean free = act.player.getAbilities().instabuild;
				if (!free && !hasExperience(act.player, VOICE)) {
					act.say("voice_too_weak", "You need %s experience points for this", VOICE);
					return false;
				}
				if (!free) {
					act.player.giveExperiencePoints(-VOICE);
				}
				act.consume();
				ItemStack voice = Compat.stack("experience_bottle", 1);
				// The last bottle turns into the full one, like it does with water. If it went elsewhere, holding the button
				// down for a moment longer would start the hymn. Here, it would throw the bottle, so that has to wait a second.
				DeepDarkCompat.coolDown(act.player, voice, 20);
				if (act.stack.isEmpty()) {
					act.player.setItemInHand(act.hand, voice);
				} else {
					act.give(voice);
				}
				act.sound("item.bottle.fill", 1, 1);
				sing(act, "block.note_block.chime", 3, 13, 18);
				return true;
			});
	}

	private static void echoShard() {
		air("echo_shard", "sonar")
			.standing()
			.rest(10)
			.does(act -> {
				Vec3 center = act.player.position();
				// It only shows them, so it works on pets and wardens as well. Players keep their hiding places.
				List<Mob> found = act.level.getEntitiesOfClass(Mob.class, AABB.ofSize(center, 48, 48, 48),
					mob -> mob.isAlive() && mob.distanceToSqr(center) <= 24 * 24);
				if (found.isEmpty()) {
					act.say("sonar_empty", "Nothing answers within 24 blocks");
					return false;
				}
				for (Mob mob : found) {
					Act.effect(mob, "glowing", 6, 1);
				}
				act.sound("block.amethyst_block.resonate", 1.5F, 0.6F);
				act.sound("block.sculk_sensor.clicking", 1, 1.4F);
				act.particles("sculk_charge_pop", center.add(0, 1, 0), 40, 1.2, 0.1);
				return true;
			});

		air("echo_shard", "echo_step")
			.sneaking()
			.does(act -> {
				GlobalPos death = lastDeath(act);
				if (death == null) {
					return false;
				}
				if (!death.dimension().equals(act.level.dimension())) {
					act.say("died_elsewhere", "You last died in another dimension");
					return false;
				}
				Vec3 spot = safeSpot(act, death.pos());
				if (spot == null) {
					act.say("no_safe_spot", "There is no safe spot within 8 blocks of where you last died");
					return false;
				}
				if (act.player.position().distanceTo(spot) < 4) {
					act.say("already_there", "This is where you last died");
					return false;
				}
				act.sound("entity.enderman.teleport", 1, 0.6F);
				act.particles("sculk_soul", act.player.position().add(0, 1, 0), 15, 0.4, 0.03);
				act.player.resetFallDistance();
				Compat.teleport(act.serverPlayer(), act.server(), spot);
				act.soundAt(spot, "entity.enderman.teleport", 1, 0.6F);
				act.particles("sculk_soul", spot.add(0, 1, 0), 15, 0.4, 0.03);
				act.consume();
				return true;
			});

		// Sneaking or not, and every shrieker: a click on one should never take the player away from it.
		block("echo_shard", "awaken")
			.when(act -> act.isBlock("sculk_shrieker"))
			.does(act -> {
				if (act.state().getValue(BlockStateProperties.CAN_SUMMON)) {
					act.say("shrieker_awake", "This shrieker is already awake");
					return false;
				}
				act.level.setBlock(act.pos(), act.state().setValue(BlockStateProperties.CAN_SUMMON, true), 3);
				act.soundAt(Vec3.atCenterOf(act.pos()), "block.sculk_catalyst.bloom", 2, 0.6F);
				act.particles("sculk_soul", Vec3.atCenterOf(act.pos()).add(0, 0.3, 0), 12, 0.3, 0.03);
				act.consume();
				return true;
			});
	}

	private static void discFragment() {
		air("disc_fragment_5", "scratch")
			.standing()
			.rest(20)
			.does(act -> {
				List<Mob> hunters = act.targetsAround(act.player.position(), 12,
					mob -> mob.getTarget() != null && (mob instanceof Enemy || mob.getTarget() == act.player));
				if (hunters.isEmpty()) {
					act.say("nobody_hunts", "No monster within 12 blocks is after anyone");
					return false;
				}
				// They would find it again right away, so the noise stays in their ears for a while.
				Timeline.repeat(1, 5 * 20, () -> hunters.forEach(DeepDarkTalents::loseTrack));
				for (Mob mob : hunters) {
					act.particles("note", mob.getEyePosition().add(0, 0.5, 0), 3, 0.3, 1);
				}
				act.sound("block.grindstone.use", 1, 1.8F);
				return true;
			});

		block("disc_fragment_5", "press_copy")
			.when(act -> act.isBlock("jukebox") && act.state().getValue(BlockStateProperties.HAS_RECORD))
			// Pressing takes a moment. Otherwise holding the button down would turn the whole stack into discs.
			.rest(3)
			.does(act -> {
				if (!(act.level.getBlockEntity(act.pos()) instanceof Container jukebox) || jukebox.getItem(0).isEmpty()) {
					return false;
				}
				act.drop(jukebox.getItem(0).copyWithCount(1));
				act.soundAt(Vec3.atCenterOf(act.pos()), "ui.stonecutter.take_result", 1, 0.8F);
				act.particles("note", Vec3.atCenterOf(act.pos()).add(0, 0.8, 0), 5, 0.3, 1);
				act.consume();
				return true;
			});

		entity("disc_fragment_5", "creeper_deal")
			.hostile()
			.when(act -> act.isEntity("creeper") && act.isTarget())
			.does(act -> {
				if (act.entity().hasCustomName()) {
					act.say("creeper_named", "This creeper has a name and doesn't want to leave");
					return false;
				}
				List<Holder<Item>> discs = new ArrayList<>();
				BuiltInRegistries.ITEM.getTagOrEmpty(ItemTags.CREEPER_DROP_MUSIC_DISCS).forEach(discs::add);
				if (discs.isEmpty()) {
					act.say("no_discs", "This creeper has nothing to trade");
					return false;
				}
				Entity creeper = act.entity();
				act.drop(new ItemStack(discs.get(act.player.getRandom().nextInt(discs.size())).value()));
				act.soundAt(creeper.position(), "entity.generic.extinguish_fire", 0.6F, 0.8F);
				act.particles("large_smoke", creeper.position().add(0, 0.9, 0), 20, 0.3, 0.02);
				creeper.discard();
				act.consume();
				return true;
			});
	}

	private static void recoveryCompass() {
		air("recovery_compass", "last_words")
			.standing()
			.does(act -> {
				GlobalPos death = lastDeath(act);
				if (death == null) {
					return false;
				}
				BlockPos at = death.pos();
				String dimension = DeepDarkCompat.dimension(death);
				switch (dimension) {
					case "overworld" -> act.say("last_words_overworld", "You last died at %s, %s, %s in the Overworld", at.getX(), at.getY(), at.getZ());
					case "the_nether" -> act.say("last_words_nether", "You last died at %s, %s, %s in the Nether", at.getX(), at.getY(), at.getZ());
					case "the_end" -> act.say("last_words_end", "You last died at %s, %s, %s in the End", at.getX(), at.getY(), at.getZ());
					default -> act.say("last_words_elsewhere", "You last died at %s, %s, %s in %s", at.getX(), at.getY(), at.getZ(), dimension);
				}
				act.sound("item.lodestone_compass.lock", 0.5F, 0.7F);
				act.particles("sculk_soul", act.player.getEyePosition(), 3, 0.3, 0.02);
				return true;
			});

		air("recovery_compass", "gather")
			.sneaking()
			.rest(20)
			.does(act -> {
				Vec3 here = act.player.position();
				List<Entity> things = act.level.getEntitiesOfClass(Entity.class, AABB.ofSize(here, 32, 32, 32),
					thing -> thing.isAlive() && thing.distanceToSqr(here) <= 16 * 16 && isUpForGrabs(act, thing));
				if (things.isEmpty()) {
					act.say("nothing_to_gather", "There is nothing to gather within 16 blocks");
					return false;
				}
				List<Entity> allowed = things.stream().filter(thing -> act.mayTakeFrom(thing.blockPosition())).toList();
				if (allowed.isEmpty()) {
					return act.refuse();
				}
				for (Entity thing : allowed) {
					thing.setDeltaMovement(Vec3.ZERO);
					thing.teleportTo(here.x, here.y, here.z);
				}
				act.sound("entity.enderman.teleport", 0.5F, 1.6F);
				act.particles("sculk_soul", here.add(0, 0.5, 0), 15, 0.5, 0.05);
				return true;
			});

		offhand("recovery_compass", "second_chance")
			.when(act -> act.player.getLastDeathLocation()
				.filter(death -> death.dimension().equals(act.level.dimension())
					&& Vec3.atBottomCenterOf(death.pos()).distanceTo(act.player.position()) <= 32)
				.isPresent())
			.does(act -> {
				if (!Compat.hasEffect(act.player, "speed")) {
					act.sound("item.lodestone_compass.lock", 0.5F, 1.4F);
					act.particles("sculk_soul", act.player.position().add(0, 0.5, 0), 8, 0.4, 0.03);
				}
				Act.aura(act.player, "speed", 3, 2);
				Act.aura(act.player, "resistance", 3, 1);
				return true;
			});
	}

	/** Where the player last died. If they never did, it tells them so and returns null. */
	private static GlobalPos lastDeath(Act act) {
		GlobalPos death = act.player.getLastDeathLocation().orElse(null);
		if (death == null) {
			act.say("never_died", "You haven't died yet");
		}
		return death;
	}

	/** The nearest spot within 8 blocks where a player can stand or swim without coming to harm, or null. */
	private static Vec3 safeSpot(Act act, BlockPos around) {
		// Nobody can get down from the roof of the Nether, so only those who died up there may go there.
		int roof = act.level.dimensionType().minY() + act.level.dimensionType().logicalHeight();
		Vec3 nearest = null;
		double distance = Double.MAX_VALUE;
		for (BlockPos pos : BlockPos.betweenClosed(around.offset(-8, -8, -8), around.offset(8, 8, 8))) {
			if (pos.distSqr(around) < distance && (pos.getY() < roof || around.getY() >= roof)) {
				Vec3 spot = spotAt(act, pos);
				if (spot != null) {
					nearest = spot;
					distance = pos.distSqr(around);
				}
			}
		}
		return nearest;
	}

	private static Vec3 spotAt(Act act, BlockPos pos) {
		BlockState head = act.level.getBlockState(pos.above());
		if (head.getFluidState().is(FluidTags.LAVA) || act.player.getType().isBlockDangerous(head)) {
			return null;
		}
		// The surface of deep water, for those who died at sea.
		if (act.level.getFluidState(pos).is(FluidTags.WATER) && head.getFluidState().isEmpty()) {
			Vec3 afloat = Vec3.atBottomCenterOf(pos);
			AABB body = act.player.getType().getDimensions().makeBoundingBox(afloat);
			if (act.level.noCollision(body) && act.level.getWorldBorder().isWithinBounds(body)) {
				return afloat;
			}
		}
		// This is how beds and boats find a place to get off. It knows about lava, fire, cactuses and the like, but it only
		// looks for them at the feet.
		return DismountHelper.findSafeDismountLocation(act.player.getType(), act.level, pos, true);
	}

	/** Experience orbs, and items that aren't meant for somebody else, unless another player is closer to them. */
	private static boolean isUpForGrabs(Act act, Entity thing) {
		return (thing instanceof ExperienceOrb || thing instanceof ItemEntity item && !DeepDarkCompat.isReserved(item, act.player))
			&& act.playersAround(thing.position(), thing.distanceTo(act.player)).stream().allMatch(other -> other == act.player);
	}

	private static void loseTrack(Mob mob) {
		Act.forget(mob);
		if (mob instanceof NeutralMob neutral) {
			neutral.stopBeingAngry();
		}
		// Piglins hold their grudges here.
		mob.getBrain().eraseMemory(MemoryModuleType.ANGRY_AT);
	}

	/** Everyone a warden suspects, not only the one it is after. */
	private static void calm(Warden warden) {
		var suspects = warden.getAngerManagement();
		for (var suspect = suspects.getActiveEntity(); suspect.isPresent(); suspect = suspects.getActiveEntity()) {
			warden.clearAnger(suspect.get());
		}
		Act.forget(warden);
		// Or it would go for the one it is roaring at as soon as it's done with that, and look where it last heard something.
		warden.getBrain().eraseMemory(MemoryModuleType.ROAR_TARGET);
		warden.getBrain().eraseMemory(MemoryModuleType.DISTURBANCE_LOCATION);
	}

	/** Counts what is in the experience bar. The total that Minecraft keeps is wrong after enchanting something. */
	private static boolean hasExperience(Player player, int points) {
		// Levels up to 16 take this many points together. Two of them are already more than anything here costs.
		int levels = Math.min(player.experienceLevel, 16);
		return levels * levels + 6 * levels + Math.round(player.experienceProgress * player.getXpNeededForNextLevel()) >= points;
	}

	/** The block sings a few notes, one after the other. They go from 0 to 24, like those of a note block. */
	private static void sing(Act act, String voice, int pause, int... notes) {
		Vec3 mouth = Vec3.atCenterOf(act.pos().relative(act.face()));
		int[] next = {0};
		Timeline.repeat(pause, pause * (notes.length - 1), () -> {
			int note = notes[next[0]++];
			act.soundAt(mouth, voice, 1.5F, (float) Math.pow(2, (note - 12) / 12.0));
			// With a count of 0, the first of the three sizes is the color of the note.
			Compat.sendParticles(act.server(), "note", mouth, 0, note / 24.0, 0, 0, 1);
		});
	}
}

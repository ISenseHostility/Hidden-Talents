package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.air;
import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.entity;
import static io.github.isensehostility.hiddentalents.Talents.offhand;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.LayeredCauldronBlock;
import net.minecraft.world.level.block.MultifaceBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/** What comes out of the sea: nautilus shells and their hearts, prismarine crystals, and the ink of glow squids. */
final class SeaTalents {
	/** Dead or alive, and in all the shapes it comes in. */
	private static final Pattern CORAL = Pattern.compile("(dead_)?\\w+_coral(_block|_fan|_wall_fan)?");
	/** With more than this left of an effect, using up another item for it would be a waste. */
	private static final int PLENTY = 20 * 20;
	/** How long it lasts, in seconds. */
	private static final int INK_CLOUD = 6;

	private SeaTalents() {
	}

	static void register() {
		nautilusShell();
		heartOfTheSea();
		prismarineCrystals();
		glowInkSac();
	}

	private static void nautilusShell() {
		block("nautilus_shell", "pocket_sea")
			// A full one takes the click as well. Otherwise, holding the button down would go on to breathe from the shell.
			.when(act -> act.isBlock("cauldron", "water_cauldron"))
			.does(act -> {
				if (!act.isBlock("cauldron")) {
					return false;
				}
				act.level.setBlock(act.pos(), Compat.block("water_cauldron").defaultBlockState().setValue(LayeredCauldronBlock.LEVEL, 3), 3);
				Vec3 surface = Vec3.atBottomCenterOf(act.pos()).add(0, 1, 0);
				act.soundAt(surface, "item.bucket.empty", 1, 1);
				act.particles("splash", surface, 20, 0.25, 0);
				return true;
			});

		entity("nautilus_shell", "dolphin_gift")
			.when(act -> act.isEntity("dolphin"))
			.does(act -> {
				if (left(act.player.getEffect(MobEffects.DOLPHINS_GRACE)) > PLENTY) {
					return false;
				}
				Act.effect(act.player, "dolphins_grace", 3 * 60, 1);
				act.soundAt(act.entity().position(), "entity.dolphin.play", 1, 1);
				act.particles("happy_villager", act.entity().getEyePosition(), 10, 0.5, 0);
				act.consume();
				return true;
			});

		air("nautilus_shell", "deep_breath")
			.rest(2 * 60)
			.does(act -> {
				if (left(act.player.getEffect(MobEffects.WATER_BREATHING)) >= 45 * 20) {
					act.say("enough_breath", "You have enough breath already");
					return false;
				}
				Act.effect(act.player, "water_breathing", 45, 1);
				act.sound("entity.player.breath", 1, 1);
				act.particles("bubble_pop", act.player.getEyePosition(), 15, 0.3, 0.02);
				return true;
			});
	}

	private static void heartOfTheSea() {
		air("heart_of_the_sea", "call_rain")
			.standing()
			.rest(10 * 60)
			.does(act -> {
				if (!act.level.dimensionType().hasSkyLight() || act.level.dimensionType().hasCeiling() || act.level.dimension() == Level.END) {
					act.say("no_weather", "There is no weather here");
					return false;
				}
				if (!SeaCompat.weatherChanges(act.server())) {
					act.say("fixed_weather", "The weather never changes in this world");
					return false;
				}
				if (!act.level.canSeeSkyFromBelowWater(BlockPos.containing(act.player.getEyePosition()))) {
					act.say("no_sky", "This only works under the open sky");
					return false;
				}
				// Other dimensions with a sky have the same weather, but in some versions only the overworld can change it.
				ServerLevel overworld = act.server().getServer().overworld();
				boolean rain = !Compat.isRaining(overworld);
				// For as long as it would last by itself.
				Compat.setRain(overworld, rain, 12000 + act.player.getRandom().nextInt(rain ? 12000 : 168000));
				act.sound(rain ? "block.conduit.activate" : "block.conduit.deactivate", 1, 1);
				act.particles("nautilus", act.player.getEyePosition(), 40, 0.3, 1.5);
				return true;
			});

		offhand("heart_of_the_sea", "sea_blood")
			.when(act -> act.player.isInWater())
			.does(act -> {
				Act.aura(act.player, "conduit_power", 5, 1);
				return true;
			});

		air("heart_of_the_sea", "sea_sense")
			.sneaking()
			.rest(10)
			.does(act -> {
				tellMonument(act, Compat.findMonument(act.server(), act.player.blockPosition()));
				return true;
			});
	}

	/** Says where the monument is, seen from the player. Null if there is none. */
	static void tellMonument(Act act, BlockPos monument) {
		if (monument == null) {
			act.say("no_monument", "There is no ocean monument anywhere near");
			act.sound("block.conduit.deactivate", 0.5F, 1.5F);
			return;
		}
		// How deep it lies isn't known, so only look at the map.
		double dx = monument.getX() + 0.5 - act.player.getX();
		double dz = monument.getZ() + 0.5 - act.player.getZ();
		double distance = Math.sqrt(dx * dx + dz * dz);
		if (distance < 30) {
			act.say("monument_here", "There is an ocean monument right here");
		} else {
			act.say("monument", "Ocean monument: %s blocks %s", Math.round(distance / 10) * 10, Act.direction(dx, dz));
			Vec3 way = new Vec3(dx / distance, 0, dz / distance);
			for (int step = 1; step <= 5; step++) {
				act.particles("nautilus", act.player.getEyePosition().add(way.scale(step)), 3, 0.1, 0);
			}
		}
		act.sound("block.conduit.ambient.short", 1, 1);
	}

	private static void prismarineCrystals() {
		block("prismarine_crystals", "revive_coral")
			// Living coral takes the click as well, so that holding the button down doesn't go on to crush crystals.
			.when(act -> CORAL.matcher(Compat.id(act.state().getBlock())).matches())
			.does(act -> {
				BlockState dead = act.state();
				String id = Compat.id(dead.getBlock());
				if (!id.startsWith("dead_")) {
					return false;
				}
				if (!isInWater(act)) {
					act.say("dry_coral", "Coral only lives in water");
					return false;
				}
				act.level.setBlock(act.pos(), Compat.block(id.substring("dead_".length())).withPropertiesOf(dead), 3);
				Vec3 middle = Vec3.atCenterOf(act.pos());
				act.soundAt(middle, "item.bone_meal.use", 1, 1);
				act.particles("happy_villager", middle, 15, 0.4, 0);
				act.consume();
				return true;
			});

		air("prismarine_crystals", "sea_eyes")
			.when(act -> act.player.isEyeInFluid(FluidTags.WATER) && left(act.player.getEffect(MobEffects.NIGHT_VISION)) <= PLENTY)
			.does(act -> {
				Act.effect(act.player, "night_vision", 90, 1);
				act.sound("block.amethyst_block.chime", 1, 1.2F);
				act.particles("glow", act.player.getEyePosition(), 12, 0.3, 0.02);
				act.consume();
				return true;
			});
	}

	private static void glowInkSac() {
		entity("glow_ink_sac", "splat")
			// Whoever sneaks wants to get away from the mob in front of them, see ink_cloud.
			.standing()
			// One that glows already can be traded with or ridden as usual. An allay with empty hands takes the ink.
			.when(act -> act.isTarget() && !act.entity().isCurrentlyGlowing() && !(act.isEntity("allay") && act.mob().getMainHandItem().isEmpty()))
			.does(act -> {
				Act.effect(act.mob(), "glowing", 60, 1);
				Vec3 middle = middleOf(act.mob());
				act.soundAt(middle, "item.glow_ink_sac.use", 1, 1);
				act.particles("glow_squid_ink", middle, 12, 0.3, 0.05);
				act.consume();
				return true;
			});

		block("glow_ink_sac", "paint")
			.standing()
			.when(act -> act.isPlainBlock() && painted(act) != null)
			.does(act -> {
				BlockPos spot = act.pos().relative(act.face());
				if (!act.mayEdit(spot)) {
					return act.refuse();
				}
				if (!act.level.setBlock(spot, painted(act), 3)) {
					return false;
				}
				Vec3 middle = Vec3.atCenterOf(act.pos()).add(new Vec3(act.face().getStepX(), act.face().getStepY(), act.face().getStepZ()).scale(0.6));
				act.soundAt(middle, "item.glow_ink_sac.use", 1, 1);
				act.particles("glow", middle, 8, 0.25, 0.02);
				act.consume();
				return true;
			});

		air("glow_ink_sac", "ink_cloud")
			.sneaking()
			// Until the last one is gone, so that holding the button down doesn't use up the whole stack.
			.rest(INK_CLOUD)
			.does(act -> {
				Act.effect(act.player, "invisibility", INK_CLOUD, 1);
				loseSight(act.player, act.targetsAround(act.player.position(), 6, mob -> isAfter(mob, act.player)));
				act.sound("entity.glow_squid.squirt", 1, 1);
				act.particles("glow_squid_ink", middleOf(act.player), 60, 0.5, 0.1);
				act.consume();
				return true;
			});
	}

	/**
	 * As long as the cloud lasts, they don't get to see further than their nose. Forgetting the player once would only help for
	 * a moment: armor gives away even the invisible, and mobs that were hit remember by whom. Hitting one opens its eyes.
	 */
	private static void loseSight(Player player, List<Mob> chasers) {
		long end = Timeline.now() + INK_CLOUD * 20;
		Map<Mob, Integer> blind = new HashMap<>();
		chasers.forEach(mob -> blind.put(mob, mob.getLastHurtByMobTimestamp()));
		Timeline.repeat(1, INK_CLOUD * 20, () -> blind.entrySet().removeIf(entry -> {
			Mob mob = entry.getKey();
			boolean hit = mob.getLastHurtByMob() != null && mob.getLastHurtByMobTimestamp() != entry.getValue();
			boolean over = hit || Timeline.now() >= end;
			SeaCompat.setNearsighted(mob, !over);
			if (!over && isAfter(mob, player)) {
				Act.forget(mob);
			}
			if (!over && mob instanceof Creeper creeper) {
				// It would go on hissing without a target.
				creeper.setSwellDir(-1);
			}
			return over;
		}));
	}

	/** Hoglins and the like only have it in their heads. */
	private static boolean isAfter(Mob mob, Player player) {
		return mob.getTarget() == player || mob.getBrain().isMemoryValue(MemoryModuleType.ATTACK_TARGET, player);
	}

	/** What the spot in front of the clicked face looks like with a patch of lichen on that face, or null if none can go there. */
	private static BlockState painted(Act act) {
		BlockPos spot = act.pos().relative(act.face());
		BlockState now = act.level.getBlockState(spot);
		if (!now.isAir() && !List.of("water", "glow_lichen").contains(Compat.id(now.getBlock()))) {
			return null;
		}
		return ((MultifaceBlock) Compat.block("glow_lichen")).getStateForPlacement(now, act.level, spot, act.face().getOpposite());
	}

	/** The same thing that coral looks for: water in the block or right next to it. */
	private static boolean isInWater(Act act) {
		if (act.state().hasProperty(BlockStateProperties.WATERLOGGED) && act.state().getValue(BlockStateProperties.WATERLOGGED)) {
			return true;
		}
		for (Direction side : Direction.values()) {
			if (act.level.getFluidState(act.pos().relative(side)).is(FluidTags.WATER)) {
				return true;
			}
		}
		return false;
	}

	private static Vec3 middleOf(LivingEntity who) {
		return who.position().add(0, who.getBbHeight() / 2, 0);
	}

	/** In ticks. */
	private static int left(MobEffectInstance effect) {
		return effect == null ? 0 : effect.isInfiniteDuration() ? Integer.MAX_VALUE : effect.getDuration();
	}
}

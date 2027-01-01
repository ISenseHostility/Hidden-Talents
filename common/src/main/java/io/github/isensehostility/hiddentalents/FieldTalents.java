package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.air;
import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.entity;
import static io.github.isensehostility.hiddentalents.Talents.look;
import static io.github.isensehostility.hiddentalents.Talents.offhand;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BambooStalkBlock;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.CactusBlock;
import net.minecraft.world.level.block.ChorusFlowerBlock;
import net.minecraft.world.level.block.ChorusPlantBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.GrassBlock;
import net.minecraft.world.level.block.GrowingPlantBodyBlock;
import net.minecraft.world.level.block.GrowingPlantHeadBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.MushroomBlock;
import net.minecraft.world.level.block.NetherWartBlock;
import net.minecraft.world.level.block.NyliumBlock;
import net.minecraft.world.level.block.SugarCaneBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/** For life outdoors: spyglasses, clocks, ice crystals, and the flowers that sniffers dig up. */
final class FieldTalents {
	/** The clock says 19:11 and 4:48. In between, it's dark enough for monsters in the open, if it doesn't rain. */
	private static final int DARK = 13188;
	private static final int LIGHT = 22812;

	private FieldTalents() {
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
		look("spyglass", "spotter")
			.every(5)
			.does(act -> {
				Mob mob = view(act).mob;
				if (mob == null) {
					return false;
				}
				// Pets and bosses don't glow, but looking at them doesn't bother anyone.
				if (act.canTarget(mob)) {
					// Only when it's a new one. This happens four times per second.
					if (!Compat.hasEffect(mob, "glowing")) {
						act.sound("block.note_block.chime", 0.5F, 1.6F);
					}
					Act.aura(mob, "glowing", 10, 1);
				}
				int health = Mth.ceil(mob.getHealth());
				int full = Mth.ceil(mob.getMaxHealth());
				int distance = Math.round(act.player.distanceTo(mob));
				if (distance == 1) {
					act.say("spotted_one_block_away", "%s: %s of %s health, 1 block away", mob.getDisplayName(), health, full);
				} else {
					act.say("spotted", "%s: %s of %s health, %s blocks away", mob.getDisplayName(), health, full, distance);
				}
				return true;
			});

		look("spyglass", "rangefinder")
			.every(5)
			.does(act -> {
				BlockHitResult hit = view(act).block;
				if (hit == null) {
					return false;
				}
				var name = act.level.getBlockState(hit.getBlockPos()).getBlock().getName();
				long distance = Math.round(hit.getLocation().distanceTo(act.player.getEyePosition()));
				if (distance == 1) {
					act.say("one_block_away", "%s: 1 block away", name);
				} else {
					act.say("blocks_away", "%s: %s blocks away", name, distance);
				}
				return true;
			});

		look("spyglass", "forecast")
			.every(5)
			.when(act -> act.player.getXRot() < 0 && hasWeather(act.level))
			.does(act -> {
				View view = view(act);
				if (view.mob != null || view.block != null) {
					return false;
				}
				long minutes = minutes(Compat.weatherLeft(act.server()));
				if (!FieldCompat.isWeatherChanging(act.server())) {
					act.say("weather_stays", "The weather is here to stay");
				} else if (Compat.isRaining(act.server())) {
					act.say("rain_stops", "The rain stops in %s min", minutes);
				} else {
					act.say("rain_starts", "Rain in %s min", minutes);
				}
				return true;
			});
	}

	/** What a raised spyglass points at: a mob, or else a block, or else neither. */
	private record View(Mob mob, BlockHitResult block) {
	}

	private static View view(Act act) {
		Vec3 eye = act.player.getEyePosition();
		Vec3 far = eye.add(act.player.getLookAngle().scale(256));
		BlockHitResult wall = trace(act, eye, far, ClipContext.Fluid.NONE);
		// Less by as much as mobs are made larger below, or the ones that lean on the other side of a door would show through it.
		double reach = wall == null ? 96 : Math.max(0, Math.min(96, wall.getLocation().distanceTo(eye) - 0.4));
		Vec3 end = eye.add(act.player.getLookAngle().scale(reach));

		Mob nearest = null;
		double nearestDistance = Double.MAX_VALUE;
		for (Mob mob : act.level.getEntitiesOfClass(Mob.class, new AABB(eye, end).inflate(1),
				mob -> mob.isAlive() && !mob.isInvisible() && mob.getRootVehicle() != act.player.getRootVehicle())) {
			// A bit larger than it is, or nobody could keep a chicken in sight from this far away.
			Optional<Vec3> hit = mob.getBoundingBox().inflate(0.4).clip(eye, end);
			if (hit.isPresent() && hit.get().distanceToSqr(eye) < nearestDistance) {
				nearest = mob;
				nearestDistance = hit.get().distanceToSqr(eye);
			}
		}
		if (nearest != null) {
			return new View(nearest, null);
		}
		// Mobs show through the surface of the water, but the ground below it isn't what one looks at.
		boolean diving = !act.level.getFluidState(BlockPos.containing(eye)).isEmpty();
		return new View(null, diving ? wall : trace(act, eye, far, ClipContext.Fluid.ANY));
	}

	/** The first block on the way that one can't see through, or null. Ends where the loaded chunks do, instead of loading more. */
	private static BlockHitResult trace(Act act, Vec3 from, Vec3 to, ClipContext.Fluid fluids) {
		ClipContext line = new ClipContext(from, to, ClipContext.Block.VISUAL, fluids, act.player);
		BlockHitResult nothing = BlockHitResult.miss(to, Direction.UP, BlockPos.containing(to));
		BlockHitResult first = BlockGetter.traverseBlocks(from, to, line, (context, pos) -> {
			LevelChunk chunk = act.level.getChunkSource().getChunkNow(pos.getX() >> 4, pos.getZ() >> 4);
			if (chunk == null) {
				return nothing;
			}
			BlockState state = chunk.getBlockState(pos);
			// Barriers are solid, but nobody sees them.
			BlockHitResult solid = state.is(Blocks.BARRIER) ? null : context.getBlockShape(state, act.level, pos).clip(from, to, pos);
			BlockHitResult fluid = context.getFluidShape(state.getFluidState(), act.level, pos).clip(from, to, pos);
			return solid == null || fluid != null && fluid.getLocation().distanceToSqr(from) < solid.getLocation().distanceToSqr(from) ? fluid : solid;
		}, context -> nothing);
		return first == nothing ? null : first;
	}

	private static boolean hasWeather(Level level) {
		return level.dimensionType().hasSkyLight() && !level.dimensionType().hasCeiling() && level.dimension() != Level.END;
	}

	/** Real ones. Never 0, because something is still about to happen. */
	private static long minutes(double ticks) {
		return Math.max(1, Math.round(ticks / 1200));
	}

	// ---- clock

	private static void clock() {
		block("clock", "hurry")
			.standing()
			.when(act -> isGrowing(act.level.getBlockState(growingEnd(act.level, act.pos()))) && !hasGlowBerries(act.state()))
			.rest(30)
			.does(act -> {
				BlockPos end = growingEnd(act.level, act.pos());
				boolean grown = false;
				boolean refused = false;
				// Things may have turned into something else each time, so look again.
				for (int i = 0; i < 40 && isGrowing(act.level.getBlockState(end)); i++) {
					if (!act.mayEdit(end)) {
						refused = true;
						break;
					}
					BlockState before = act.level.getBlockState(end);
					before.randomTick(act.server(), end, act.level.getRandom());
					BlockPos next = growingEnd(act.level, end);
					// Bamboo stays the same when it gets longer, there's just more of it.
					grown |= act.level.getBlockState(end) != before || !next.equals(end);
					end = next;
				}
				if (!grown && refused) {
					return act.refuse();
				}
				if (!grown) {
					act.say("cannot_grow", "This can't grow here right now");
					return false;
				}
				act.soundAt(Vec3.atCenterOf(act.pos()), "item.bone_meal.use", 1, 1.5F);
				act.particles("happy_villager", Vec3.atCenterOf(act.pos()), 15, 0.35, 0);
				return true;
			});

		air("clock", "almanac")
			.standing()
			.does(act -> {
				long time = Compat.dayTime(act.level);
				long day = time / 24000 + 1;
				int hour = (int) (time % 24000);
				String clock = String.format("%d:%02d", (hour / 1000 + 6) % 24, hour % 1000 * 60 / 1000);
				double speed = FieldCompat.clockSpeed(act.server());
				if (speed <= 0) {
					act.say("time_stands_still", "Day %s, %s: time stands still", day, clock);
				} else if (hour >= DARK && hour < LIGHT) {
					act.say("light_in", "Day %s, %s: light in %s min", day, clock, minutes((LIGHT - hour) / speed));
				} else {
					act.say("dark_in", "Day %s, %s: dark in %s min", day, clock, minutes(Math.floorMod(DARK - hour, 24000) / speed));
				}
				act.sound("block.note_block.hat", 0.6F, 1.6F);
				return true;
			});

		air("clock", "stop_time")
			.sneaking()
			.rest(60)
			.does(act -> {
				// Stopping someone's horse would stop them as well.
				List<Mob> mobs = act.targetsAround(act.player.position(), 8).stream()
					.filter(mob -> mob.getPassengers().stream().noneMatch(Player.class::isInstance))
					.toList();
				if (mobs.isEmpty()) {
					act.say("nobody_to_stop", "There are no mobs within 8 blocks");
					return false;
				}
				for (Mob mob : mobs) {
					stop(mob, 5 * 20);
					act.particles("end_rod", mob.getBoundingBox().getCenter(), 8, 0.4, 0.01);
				}
				act.sound("block.beacon.deactivate", 1, 1.4F);
				return true;
			});
	}

	/**
	 * Plants that grow by random ticks. This goes by class, so that crops of other mods are in as well. It leaves out what
	 * has random ticks for other reasons, or this would be a machine for rusting copper, melting ice and drying farmland.
	 * Grass, nylium, leaves and mushrooms count as growing for bone meal, but all that time does is spread or remove them.
	 * Vines only spread, too.
	 */
	private static boolean isGrowing(BlockState state) {
		Block block = state.getBlock();
		boolean grows = block instanceof BonemealableBlock
			&& !(block instanceof GrassBlock || block instanceof NyliumBlock || block instanceof LeavesBlock || block instanceof MushroomBlock);
		return state.isRandomlyTicking() && (grows || isColumn(block) || block instanceof NetherWartBlock || block instanceof ChorusFlowerBlock);
	}

	/** The vines never stop growing for good, so a click has to be able to pick these. Bone meal does it the same way. */
	private static boolean hasGlowBerries(BlockState state) {
		return state.hasProperty(BlockStateProperties.BERRIES) && state.getValue(BlockStateProperties.BERRIES);
	}

	/** Plants that stack blocks of the same kind and only grow at the top. */
	private static boolean isColumn(Block block) {
		return block instanceof SugarCaneBlock || block instanceof CactusBlock || block instanceof BambooStalkBlock;
	}

	/** Most tall plants only grow at one end. A click anywhere else on the plant means that end. */
	private static BlockPos growingEnd(Level level, BlockPos clicked) {
		BlockPos pos = foot(level, clicked);
		Block block = level.getBlockState(pos).getBlock();
		if (isColumn(block)) {
			while (level.getBlockState(pos.above()).getBlock() == block) {
				pos = pos.above();
			}
		} else if (block instanceof ChorusPlantBlock) {
			for (Direction side : Direction.values()) {
				if (level.getBlockState(pos.relative(side)).getBlock() instanceof ChorusFlowerBlock) {
					return pos.relative(side);
				}
			}
		} else if (block instanceof GrowingPlantBodyBlock) {
			// Kelp and twisting vines grow upwards, weeping vines and cave vines downwards.
			for (Direction way : new Direction[] {Direction.UP, Direction.DOWN}) {
				BlockPos end = pos;
				while (level.getBlockState(end).getBlock() instanceof GrowingPlantBodyBlock) {
					end = end.relative(way);
				}
				if (level.getBlockState(end).getBlock() instanceof GrowingPlantHeadBlock) {
					return end;
				}
			}
		}
		return pos;
	}

	/** The lower half of plants that are two blocks tall. */
	private static BlockPos foot(Level level, BlockPos pos) {
		BlockState state = level.getBlockState(pos);
		boolean upper = state.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF) && state.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == DoubleBlockHalf.UPPER;
		return upper ? pos.below() : pos;
	}

	/**
	 * Holds a mob in place and keeps it from attacking. Switching its AI off would do the same, but that is saved with the
	 * mob: if the server stopped before the time is up, it would never move again. So this only does things that Minecraft
	 * doesn't save, apart from two effects that end by themselves.
	 */
	private static void stop(Mob mob, int ticks) {
		Act.aura(mob, "slowness", ticks / 20.0, 100);
		Act.aura(mob, "weakness", ticks / 20.0, 100);
		Vec3[] spot = {mob.position()};
		float body = mob.getYRot();
		float head = mob.getYHeadRot();
		float pitch = mob.getXRot();
		List<GoalSelector> goals = goals(mob);
		long end = Timeline.now() + ticks;
		Timeline.repeat(1, ticks, () -> {
			boolean over = Timeline.now() >= end;
			for (GoalSelector selector : goals) {
				for (Goal.Flag flag : Goal.Flag.values()) {
					selector.setControlFlag(flag, over);
				}
			}
			if (over || !mob.isAlive()) {
				return;
			}
			Act.forget(mob);
			mob.stopUsingItem();
			mob.getNavigation().stop();
			if (mob instanceof Creeper creeper) {
				creeper.setSwellDir(-1);
			}
			mob.setDeltaMovement(Vec3.ZERO);
			mob.resetFallDistance();
			if (!mob.isPassenger()) {
				// Nothing moves this far in a tick. Someone took it elsewhere, with a popped chorus fruit for example, so it stands still there.
				if (mob.position().distanceToSqr(spot[0]) > 2 * 2) {
					spot[0] = mob.position();
				}
				mob.setPos(spot[0]);
			}
			mob.setYRot(body);
			mob.setYBodyRot(body);
			mob.setYHeadRot(head);
			mob.setXRot(pitch);
		});
	}

	/**
	 * What a mob does and who it is after. Minecraft doesn't let others at the latter, but there are no other fields of this
	 * type, so they can be found without knowing their names. If that fails, the rest of {@link #stop} still does most of it.
	 */
	private static List<GoalSelector> goals(Mob mob) {
		List<GoalSelector> goals = new ArrayList<>();
		for (Field field : Mob.class.getDeclaredFields()) {
			if (field.getType() == GoalSelector.class) {
				try {
					field.setAccessible(true);
					goals.add((GoalSelector) field.get(mob));
				} catch (ReflectiveOperationException | RuntimeException error) {
					Config.LOGGER.debug("Could not look into {}", mob, error);
				}
			}
		}
		return goals;
	}

	// ---- ice crystal

	private static void iceCrystal() {
		for (Talent talent : List.of(air("ice_crystal", "freeze_water"), alsoOnBlocks("ice_crystal", "freeze_water"))) {
			talent.standing()
				.when(act -> {
					BlockPos water = source(act, "water");
					return water != null && canFreeze(act.level, water);
				})
				.does(act -> {
					BlockPos water = source(act, "water");
					BlockState ice = Compat.block("ice").defaultBlockState();
					boolean frozen = false;
					boolean occupied = false;
					boolean refused = false;
					for (BlockPos pos : BlockPos.betweenClosed(water.offset(-2, 0, -2), water.offset(2, 0, 2))) {
						if (!canFreeze(act.level, pos)) {
							continue;
						}
						if (!act.mayEdit(pos)) {
							refused = true;
							continue;
						}
						// Whoever swims there, the player included, would be stuck in it.
						if (act.level.isUnobstructed(ice, pos, CollisionContext.empty())) {
							act.level.setBlock(pos, ice, 3);
							frozen = true;
						} else {
							occupied = true;
						}
					}
					if (!frozen) {
						if (occupied) {
							act.say("water_occupied", "This water can't freeze while someone is in it");
						} else if (refused) {
							act.refuse();
						}
						return false;
					}
					Vec3 surface = Vec3.atBottomCenterOf(water.above());
					act.soundAt(surface, "block.glass.place", 1, 0.7F);
					act.particles("snowflake", surface, 40, 1.2, 0.02);
					useUpCrystal(act);
					return true;
				});
		}

		for (Talent talent : List.of(air("ice_crystal", "freeze_lava"), alsoOnBlocks("ice_crystal", "freeze_lava"))) {
			talent.standing()
				.when(act -> source(act, "lava") != null)
				.does(act -> {
					BlockPos lava = source(act, "lava");
					if (!act.mayEdit(lava)) {
						return act.refuse();
					}
					act.level.setBlock(lava, Compat.block("obsidian").defaultBlockState(), 3);
					act.soundAt(Vec3.atCenterOf(lava), "block.lava.extinguish", 1, 1);
					act.particles("cloud", Vec3.atBottomCenterOf(lava.above()), 12, 0.3, 0.02);
					useUpCrystal(act);
					return true;
				});
		}

		entity("ice_crystal", "chill")
			.hostile()
			.when(act -> act.isTarget() && !wantsClick(act))
			.does(act -> {
				Mob mob = act.mob();
				if (mob.isOnFire()) {
					act.say("too_hot", "%s is too hot to freeze", mob.getDisplayName());
					return false;
				}
				if (!mob.canFreeze()) {
					act.say("feels_no_cold", "%s doesn't feel the cold", mob.getDisplayName());
					return false;
				}
				// Minecraft stops counting there by itself, so anything above it is a crystal that still works.
				if (mob.getTicksFrozen() > mob.getTicksRequiredToFreeze()) {
					return false;
				}
				// Mobs thaw by 2 each tick, and it hurts for as long as they're above the limit.
				mob.setTicksFrozen(mob.getTicksRequiredToFreeze() + 8 * 20 * 2);
				Act.effect(mob, "slowness", 8, 2);
				act.soundAt(mob.position(), "entity.player.hurt_freeze", 1, 0.8F);
				act.particles("snowflake", mob.getBoundingBox().getCenter(), 25, 0.4, 0.03);
				act.consume();
				return true;
			});

		air("ice_crystal", "douse")
			.sneaking()
			.when(act -> act.player.isOnFire() || !fires(act).isEmpty())
			.does(FieldTalents::douse);

		// Whoever is on fire has no time to look for some air to click on.
		alsoOnBlocks("ice_crystal", "douse")
			.sneaking()
			.when(act -> act.player.isOnFire())
			.does(FieldTalents::douse);
	}

	/**
	 * A right-click on water, lava or the air counts as one on the ground behind it, if there is some in reach. This makes
	 * the talent work then as well, unless that is a chest or the like. It's still the same talent, so it shouldn't be in the
	 * list twice.
	 */
	private static Talent alsoOnBlocks(String item, String name) {
		Talent twin = block(item, name).when(Act::isPlainBlock);
		Talents.ALL.remove(twin);
		return twin;
	}

	private static boolean douse(Act act) {
		if (act.player.isInLava()) {
			// It would only light them again, one crystal after the other.
			act.say("in_lava", "Get out of the lava first");
			return false;
		}
		List<BlockPos> fires = fires(act).stream().filter(act::mayEdit).toList();
		if (fires.isEmpty() && !act.player.isOnFire()) {
			return act.refuse();
		}
		for (BlockPos fire : fires) {
			act.level.removeBlock(fire, false);
			act.particles("cloud", Vec3.atCenterOf(fire), 4, 0.25, 0.01);
		}
		act.player.clearFire();
		act.sound("block.fire.extinguish", 0.8F, 1);
		act.particles("snowflake", act.player.position().add(0, 1, 0), 30, 0.6, 0.05);
		useUpCrystal(act);
		return true;
	}

	/** Fire and soul fire within 4 blocks. */
	private static List<BlockPos> fires(Act act) {
		BlockPos center = act.player.blockPosition();
		return BlockPos.betweenClosedStream(center.offset(-4, -4, -4), center.offset(4, 4, 4))
			.filter(pos -> pos.distSqr(center) <= 16 && act.level.getBlockState(pos).getBlock() instanceof BaseFireBlock)
			.map(BlockPos::immutable)
			.toList();
	}

	/** The water or lava source that the player looks at, within 5 blocks, or null. It's how a bucket finds one, too. */
	private static BlockPos source(Act act, String fluid) {
		Vec3 eye = act.player.getEyePosition();
		Vec3 end = eye.add(act.player.getLookAngle().scale(5));
		BlockHitResult hit = act.level.clip(new ClipContext(eye, end, ClipContext.Block.OUTLINE, ClipContext.Fluid.SOURCE_ONLY, act.player));
		return hit.getType() == HitResult.Type.BLOCK && isSource(act.level, hit.getBlockPos(), fluid) ? hit.getBlockPos() : null;
	}

	/** Nothing but a source: no waterlogged blocks, no bubble columns. */
	private static boolean isSource(Level level, BlockPos pos, String fluid) {
		BlockState state = level.getBlockState(pos);
		return Compat.id(state.getBlock()).equals(fluid) && state.getFluidState().isSource();
	}

	private static boolean canFreeze(Level level, BlockPos pos) {
		return isSource(level, pos, "water") && level.getBlockState(pos.above()).isAir();
	}

	/** The crystal is a block. While the button is still down, the next one would be placed on the new ice right away. */
	private static void useUpCrystal(Act act) {
		FieldCompat.pause(act.player, act.stack, 15);
		act.consume();
	}

	/** Whether a right-click on this mob already does something that players need: trading, riding, feeding it, or giving it the item. */
	private static boolean wantsClick(Act act) {
		return act.entity() instanceof Merchant || act.isEntity("allay", "mooshroom") || FieldCompat.isMount(act.mob())
			|| act.entity() instanceof Animal animal && animal.isFood(act.stack);
	}

	// ---- torchflower

	private static void torchflower() {
		// Night Vision starts to flicker when there are less than 10 seconds left of it.
		offhand("torchflower", "bright_eyes")
			.every(40)
			.does(act -> {
				Act.aura(act.player, "night_vision", 15, 1);
				return true;
			});

		entity("torchflower", "ignite")
			.hostile()
			.when(act -> act.isTarget() && !wantsClick(act))
			.does(act -> {
				Mob mob = act.mob();
				if (mob.fireImmune()) {
					act.say("fireproof", "%s doesn't burn", mob.getDisplayName());
					return false;
				}
				if (mob.isInWaterOrRain()) {
					act.say("too_wet", "%s is too wet to burn", mob.getDisplayName());
					return false;
				}
				if (mob.isOnFire()) {
					return false;
				}
				Compat.ignite(mob, 8);
				act.soundAt(mob.position(), "item.firecharge.use", 0.8F, 1.2F);
				act.particles("flame", mob.getBoundingBox().getCenter(), 20, 0.35, 0.03);
				act.consume();
				return true;
			});
	}

	// ---- pitcher plant

	private static void pitcherPlant() {
		air("pitcher_plant", "sip")
			.when(act -> act.player.getHealth() < act.player.getMaxHealth() || FieldCompat.hasHarmful(act.player))
			.does(act -> {
				if (Rest.left(act.player, "pitcher_plant.sip") > 0) {
					return false;
				}
				act.player.heal(6);
				Compat.removeHarmful(act.player);
				act.sound("entity.generic.drink", 1, 1);
				act.particles("happy_villager", act.player.position().add(0, 1, 0), 10, 0.4, 0);
				act.consume();
				return true;
			});

		// Minecraft would plant it there. This takes the place of that, but sneaking still does it.
		block("pitcher_plant", "watering_can")
			.standing()
			.when(act -> farmland(act) != null && !isUsable(act))
			.rest(30)
			.does(FieldTalents::water);

		entity("pitcher_plant", "bug_trap")
			.hostile()
			.when(act -> act.isTarget() && act.isEntity("silverfish", "endermite", "cave_spider"))
			.does(act -> {
				Mob bug = act.mob();
				if (bug.hasCustomName()) {
					act.say("bug_has_a_name", "The plant won't eat anyone who has a name");
					return false;
				}
				act.drop(Compat.stack("slime_ball", 2));
				act.soundAt(bug.position(), "entity.frog.eat", 1, 0.8F);
				act.particles("item_slime", bug.getBoundingBox().getCenter(), 15, 0.3, 0.05);
				bug.discard();
				// The plant is a block, and the bug isn't in the way of the next click anymore.
				FieldCompat.pause(act.player, act.stack, 10);
				Rest.start(act.player, "pitcher_plant.sip", 20);
				act.consume();
				return true;
			});
	}

	/** The farmland that was clicked, or that the clicked plant grows on, or null. */
	private static BlockPos farmland(Act act) {
		BlockPos pos = foot(act.level, act.pos());
		return isFarmland(act.level, pos) ? pos : isFarmland(act.level, pos.below()) ? pos.below() : null;
	}

	private static boolean isFarmland(Level level, BlockPos pos) {
		return Compat.id(level.getBlockState(pos).getBlock()).equals("farmland");
	}

	/** Not everything on a field is a crop. Fence gates want to be opened, and berries that are ripe want to be picked. */
	private static boolean isUsable(Act act) {
		Block block = act.state().getBlock();
		return !isGrowing(act.state()) && (block instanceof FenceGateBlock || block instanceof SweetBerryBushBlock || !act.isPlainBlock());
	}

	private static boolean water(Act act) {
		BlockPos center = farmland(act);
		List<BlockPos> field = new ArrayList<>();
		boolean needed = false;
		boolean refused = false;
		for (BlockPos spot : BlockPos.betweenClosed(center.offset(-3, 0, -3), center.offset(3, 0, 3))) {
			BlockPos soil = spot.immutable();
			if (!isFarmland(act.level, soil)) {
				continue;
			}
			if (!act.mayEdit(soil)) {
				refused = true;
				continue;
			}
			BlockState state = act.level.getBlockState(soil);
			if (state.getValue(BlockStateProperties.MOISTURE) < 7) {
				act.level.setBlock(soil, state.setValue(BlockStateProperties.MOISTURE, 7), 2);
				needed = true;
			}
			for (int i = 0; i < 2 && isGrowing(act.level.getBlockState(soil.above())); i++) {
				act.level.getBlockState(soil.above()).randomTick(act.server(), soil.above(), act.level.getRandom());
				needed = true;
			}
			field.add(soil);
		}
		if (refused && field.isEmpty()) {
			return act.refuse();
		}
		if (!needed) {
			act.say("field_is_wet", "This field has all it needs");
			return false;
		}
		for (BlockPos soil : field) {
			act.particles("splash", Vec3.atBottomCenterOf(soil.above()), 3, 0.25, 0);
		}
		act.soundAt(Vec3.atCenterOf(center), "item.bucket.empty", 0.8F, 1.3F);
		return true;
	}
}

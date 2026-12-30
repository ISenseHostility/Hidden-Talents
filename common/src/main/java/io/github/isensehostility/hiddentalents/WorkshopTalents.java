package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.entity;
import static io.github.isensehostility.hiddentalents.Talents.offhand;
import static io.github.isensehostility.hiddentalents.Talents.onBlock;
import static io.github.isensehostility.hiddentalents.Talents.onEntity;

import java.util.Set;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Fletching tables, minecarts with furnace, brushes and heavy cores. */
final class WorkshopTalents {
	/** The infested bricks look just like the others, and a brush shouldn't give away which ones they are. */
	private static final Set<String> MOSSY = Set.of(
		"mossy_cobblestone", "mossy_cobblestone_stairs", "mossy_cobblestone_slab", "mossy_cobblestone_wall",
		"mossy_stone_bricks", "mossy_stone_brick_stairs", "mossy_stone_brick_slab", "mossy_stone_brick_wall",
		"infested_mossy_stone_bricks");

	private WorkshopTalents() {
	}

	static void register() {
		fletchingTable();
		furnaceMinecart();
		brush();
		heavyCore();
	}

	private static void fletchingTable() {
		onBlock("fletching_table", "carve")
			.when(act -> act.holds("flint"))
			.does(act -> {
				boolean stick = act.count("stick") > 0;
				boolean feather = act.count("feather") > 0;
				if (!stick && !feather) {
					act.say("carve_needs_both", "You also need a stick and a feather");
					return false;
				}
				if (!stick) {
					act.say("carve_needs_stick", "You also need a stick");
					return false;
				}
				if (!feather) {
					act.say("carve_needs_feather", "You also need a feather");
					return false;
				}
				act.take("stick", 1);
				act.take("feather", 1);
				act.consume();
				act.give(Compat.stack("arrow", 6));
				onTheTable(act, "entity.villager.work_fletcher", "crit");
				return true;
			});

		onBlock("fletching_table", "tip")
			.when(act -> Compat.isPotion(act.stack))
			.does(act -> {
				int arrows = Math.min(16, act.count("arrow"));
				if (arrows == 0) {
					act.say("tip_needs_arrows", "You carry no arrows to tip");
					return false;
				}
				ItemStack tipped = Compat.tipArrows(act.stack, arrows);
				act.take("arrow", arrows);
				act.consumeAndReturn("glass_bottle");
				act.give(tipped);
				onTheTable(act, "item.bottle.empty", "witch");
				return true;
			});

		onBlock("fletching_table", "spectral")
			.when(act -> act.holds("glowstone_dust"))
			.does(act -> {
				if (act.count("arrow") < 2) {
					act.say("spectral_needs_arrows", "You also need 2 arrows");
					return false;
				}
				act.take("arrow", 2);
				act.consume();
				act.give(Compat.stack("spectral_arrow", 2));
				onTheTable(act, "block.amethyst_block.chime", "glow");
				return true;
			});

		onBlock("fletching_table", "restring")
			.when(act -> act.holds("bow", "crossbow", "fishing_rod") && act.stack.isDamaged())
			.does(act -> {
				if (act.count("string") == 0) {
					act.say("restring_needs_string", "You also need a piece of string");
					return false;
				}
				act.take("string", 1);
				Act.repair(act.stack, act.stack.getMaxDamage() / 4);
				onTheTable(act, "block.tripwire.attach", "crit");
				return true;
			});
	}

	private static void onTheTable(Act act, String sound, String particle) {
		Vec3 top = Vec3.atBottomCenterOf(act.pos().above()).add(0, 0.15, 0);
		act.soundAt(top, sound, 1, 1);
		act.particles(particle, top, 8, 0.2, 0.02);
	}

	private static void furnaceMinecart() {
		onEntity("furnace_minecart", "smelt")
			// Coal is what the minecart runs on. And tools and armor, the horse's too, shouldn't turn into a nugget at a click: they don't stack.
			.when(act -> !act.emptyHand() && !act.holds("coal", "charcoal") && act.stack.isStackable() && WorkshopCompat.canSmelt(act.level, act.stack))
			.does(act -> {
				ItemStack smelted = Compat.smelt(act.server(), act.stack);
				if (smelted.isEmpty()) {
					return false;
				}
				String fuel = act.count("coal") > 0 ? "coal" : "charcoal";
				if (act.count(fuel) == 0) {
					act.say("smelt_needs_coal", "You also need coal or charcoal");
					return false;
				}
				act.take(fuel, 1);
				for (int left = Math.min(8, act.stack.getCount()); left > 0; left--) {
					act.consume();
					act.give(smelted.copy());
				}
				act.soundAt(act.entity().position(), "block.blastfurnace.fire_crackle", 1, 1);
				act.particles("flame", overCart(act), 12, 0.25, 0.02);
				return true;
			});

		onEntity("furnace_minecart", "coal_block")
			.when(act -> act.holds("coal_block"))
			.does(act -> {
				boolean creative = act.player.getAbilities().instabuild;
				ItemStack coal = Compat.stack("coal", 9);
				// Minecraft only takes coal from a hand, and only as much as fits. That's never all nine.
				act.player.setItemInHand(act.hand, coal);
				try {
					for (int i = 0; i < 9; i++) {
						Compat.feedFurnaceCart(act.entity(), act.player, act.hand);
					}
				} finally {
					act.player.setItemInHand(act.hand, act.stack);
				}
				if (!creative) {
					if (coal.getCount() == 9) {
						act.say("cart_full", "This minecart can't take any more coal");
						return false;
					}
					act.consume();
					if (!coal.isEmpty()) {
						act.give(coal);
					}
				}
				act.soundAt(act.entity().position(), "block.furnace.fire_crackle", 1, 0.8F);
				act.particles("large_smoke", overCart(act), 10, 0.2, 0.02);
				return true;
			});

		onEntity("furnace_minecart", "whistle")
			.sneaking()
			// Without a rest, holding the button down would send everyone up into the sky.
			.rest(3)
			.when(Act::emptyHand)
			.does(act -> {
				Vec3 cart = act.entity().position();
				for (Mob mob : act.targetsAround(cart, 8)) {
					Vec3 away = new Vec3(mob.getX() - cart.x, 0, mob.getZ() - cart.z).normalize();
					Compat.push(mob, away.scale(0.9).add(0, 0.3, 0));
				}
				act.soundAt(cart, "block.note_block.flute", 2, 1.8F);
				act.soundAt(cart, "block.fire.extinguish", 1, 1.6F);
				act.particles("cloud", overCart(act), 15, 0.15, 0.08);
				return true;
			});
	}

	private static Vec3 overCart(Act act) {
		return act.entity().position().add(0, 1.1, 0);
	}

	private static void brush() {
		block("brush", "clean")
			.when(act -> MOSSY.contains(Compat.id(act.state().getBlock())))
			.does(act -> {
				BlockState mossy = act.state();
				Block clean = Compat.block(Compat.id(mossy.getBlock()).replace("mossy_", ""));
				act.level.setBlock(act.pos(), clean.withPropertiesOf(mossy), 3);
				act.drop(Compat.stack("moss_carpet", 1));
				brushOff(act, "item.brush.brushing.generic", Compat.block("moss_block").defaultBlockState());
				return true;
			});

		block("brush", "sift")
			.when(act -> act.isBlock("gravel"))
			.does(act -> {
				BlockState gravel = act.state();
				act.level.setBlock(act.pos(), Compat.block("sand").defaultBlockState(), 3);
				act.drop(Compat.stack("flint", 1));
				brushOff(act, "item.brush.brushing.gravel", gravel);
				return true;
			});

		entity("brush", "groom")
			// A client isn't told who a horse belongs to. If it left the click to Minecraft, the player could get on right after grooming it.
			.when(act -> act.entity() instanceof Mob pet && (Compat.isPetOf(pet, act.player) || Compat.isTameHorse(pet))
				&& (pet.getHealth() < pet.getMaxHealth() || act.isEntity("cat")))
			.rest(30)
			.does(act -> {
				if (!Compat.isPetOf(act.entity(), act.player)) {
					act.say("groom_not_yours", "This animal doesn't belong to you");
					return false;
				}
				act.mob().heal(8);
				if (act.isEntity("cat")) {
					act.drop(Compat.stack("string", 1));
					act.soundAt(act.entity().position(), "entity.cat.purr", 1, 1);
				}
				act.soundAt(act.entity().position(), "item.brush.brushing.generic", 1, 1);
				act.particles("heart", act.entity().getEyePosition(), 6, 0.4, 0);
				Compat.wear(act.stack, act.player, act.hand, 1);
				return true;
			});
	}

	/** Wears the brush down and lets bits of a block fly off the clicked one. */
	private static void brushOff(Act act, String sound, BlockState bits) {
		act.soundAt(Vec3.atCenterOf(act.pos()), sound, 1, 1);
		act.level.levelEvent(2001, act.pos(), Block.getId(bits));
		Compat.wear(act.stack, act.player, act.hand, 1);
	}

	private static void heavyCore() {
		block("heavy_core", "slam")
			.sneaking()
			.when(act -> ground(act) != null && act.isPlainBlock())
			.rest(8)
			.does(act -> {
				BlockPos ground = ground(act);
				Vec3 center = Vec3.atBottomCenterOf(ground.above());
				for (Mob mob : act.targetsAround(center, 5)) {
					Compat.hurt(act.server(), mob, act.player, 6);
					// Just short of 3 blocks up, so that the fall doesn't hurt as well. Being hurt already lifts some of them.
					Compat.push(mob, new Vec3(0, 0.68 - mob.getDeltaMovement().y, 0));
				}
				act.soundAt(center, "item.mace.smash_ground_heavy", 1, 1);
				// The dust that a mace raises.
				act.level.levelEvent(2013, ground, 750);
				return true;
			});

		offhand("heavy_core", "anchor")
			.every(5)
			.does(act -> {
				anchor(act, true);
				return true;
			})
			// Neither of them is saved, so nobody comes back from death or from a break with one but without the core.
			.otherwise(act -> anchor(act, false));

		block("heavy_core", "smith")
			.when(act -> act.isBlock("chipped_anvil", "damaged_anvil"))
			.rest(5 * 60)
			.does(act -> {
				Block better = Compat.block(act.isBlock("chipped_anvil") ? "anvil" : "chipped_anvil");
				act.level.setBlock(act.pos(), better.withPropertiesOf(act.state()), 3);
				Vec3 top = Vec3.atBottomCenterOf(act.pos().above());
				act.soundAt(top, "block.anvil.use", 1, 0.8F);
				act.particles("crit", top, 15, 0.3, 0.2);
				return true;
			});
	}

	/** The ground that was clicked, or null if it was a wall or a ceiling. */
	private static BlockPos ground(Act act) {
		BlockPos pos = act.pos();
		// Grass counts as the ground below it from every side, or the core would end up in it. Some of it is two blocks high.
		while (pos.getY() > act.pos().getY() - 2 && act.level.getBlockState(pos).canBeReplaced()) {
			pos = pos.below();
		}
		boolean throughGrass = !pos.equals(act.pos()) && !act.level.getBlockState(pos).canBeReplaced();
		return act.face() == Direction.UP || throughGrass ? pos : null;
	}

	private static void anchor(Act act, boolean anchored) {
		Compat.setAnchored(act.player, anchored);
		WorkshopCompat.setBlastAnchored(act.player, anchored);
	}
}

package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.Talents.air;
import static io.github.isensehostility.hiddentalents.Talents.block;
import static io.github.isensehostility.hiddentalents.Talents.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/** Poisonous potatoes and dead bushes, and what armadillos and rabbits leave behind. */
final class ForgottenTalents {
	private ForgottenTalents() {
	}

	static void register() {
		poisonousPotato();
		deadBush();
		rabbitHide();
		armadilloScute();
	}

	private static void poisonousPotato() {
		block("poisonous_potato", "compost")
			.standing()
			.when(ForgottenTalents::isOpenComposter)
			.does(act -> compost(act, 0.85F));

		block("poisonous_potato", "plant")
			.standing()
			.when(act -> act.isBlock("farmland") && act.face() == Direction.UP && act.level.getBlockState(act.pos().above()).isAir()
				&& Compat.block("potatoes").defaultBlockState().canSurvive(act.level, act.pos().above()))
			.does(act -> {
				BlockPos above = act.pos().above();
				act.level.setBlock(above, Compat.block("potatoes").defaultBlockState(), 3);
				act.soundAt(Vec3.atCenterOf(above), "item.crop.plant", 1, 1);
				act.consume();
				return true;
			});

		block("poisonous_potato", "stink_trap")
			.sneaking()
			.when(act -> act.face() == Direction.UP && act.isPlainBlock())
			// Or else holding the button would mash the whole stack.
			.rest(3)
			.does(act -> {
				Vec3 center = Vec3.atBottomCenterOf(act.pos().above()).add(0, 0.5, 0);
				Timeline.repeat(10, 15 * 20, () -> {
					act.particles("sneeze", center, 25, 1.1, 0.01);
					for (Mob mob : act.targetsAround(center, 2.5)) {
						Act.effect(mob, "poison", 5, 1);
					}
				});
				act.soundAt(center, "block.slime_block.break", 1, 0.6F);
				act.consume();
				return true;
			});
	}

	private static void deadBush() {
		block("dead_bush", "compost")
			.standing()
			.when(ForgottenTalents::isOpenComposter)
			.does(act -> compost(act, 0.5F));

		block("dead_bush", "kindling")
			.standing()
			.when(act -> act.isBlock("campfire", "soul_campfire") && !act.state().getValue(BlockStateProperties.WATERLOGGED)
				&& !(act.state().getValue(BlockStateProperties.LIT) && act.state().getValue(BlockStateProperties.SIGNAL_FIRE)))
			.does(act -> {
				BlockState campfire = act.state();
				boolean wasLit = campfire.getValue(BlockStateProperties.LIT);
				act.level.setBlock(act.pos(), campfire.setValue(wasLit ? BlockStateProperties.SIGNAL_FIRE : BlockStateProperties.LIT, true), 11);
				act.soundAt(Vec3.atCenterOf(act.pos()), wasLit ? "block.fire.ambient" : "item.flintandsteel.use", 1, 1);
				act.particles("flame", Vec3.atCenterOf(act.pos()), 12, 0.25, 0.02);
				act.consume();
				return true;
			});

		entity("dead_bush", "goat_snack")
			.when(act -> act.isEntity("goat") && !((LivingEntity) act.entity()).isBaby())
			.does(act -> {
				if (!Compat.dropGoatHorn(act.entity())) {
					act.say("no_horns", "This goat has no horns left");
					return false;
				}
				act.soundAt(act.entity().position(), "entity.goat.eat", 1, 1);
				act.particles("happy_villager", act.entity().getEyePosition(), 8, 0.4, 0);
				act.consume();
				return true;
			});
	}

	private static void rabbitHide() {
		air("rabbit_hide", "hare_steps")
			.standing()
			// Not while it still works, so that holding the button down doesn't use up the whole stack.
			.when(act -> Compat.effectLevel(act.player, "jump_boost") < 2)
			.does(act -> {
				Act.effect(act.player, "jump_boost", 20, 2);
				Act.effect(act.player, "speed", 20, 1);
				act.sound("entity.rabbit.jump", 1, 1);
				act.consume();
				return true;
			});

		air("rabbit_hide", "patch")
			.sneaking()
			.when(act -> !act.mostWornArmor(piece -> Compat.id(piece.getItem()).startsWith("leather_")).isEmpty())
			.does(act -> {
				Act.repair(act.mostWornArmor(piece -> Compat.id(piece.getItem()).startsWith("leather_")), 25);
				act.sound("item.armor.equip_leather", 1, 0.8F);
				act.consume();
				return true;
			});
	}

	private static void armadilloScute() {
		air("armadillo_scute", "curl_up")
			.standing()
			.rest(40)
			.does(act -> {
				Act.effect(act.player, "resistance", 5, 4);
				Act.effect(act.player, "slowness", 5, 6);
				act.sound("entity.armadillo.roll", 1, 1);
				return true;
			});

		air("armadillo_scute", "armor_plate")
			.sneaking()
			.when(act -> !act.mostWornArmor(piece -> true).isEmpty())
			.does(act -> {
				Act.repair(act.mostWornArmor(piece -> true), 50);
				act.sound("item.armor.equip_chain", 1, 0.8F);
				act.consume();
				return true;
			});
	}

	private static boolean isOpenComposter(Act act) {
		return act.isBlock("composter") && act.state().getValue(ComposterBlock.LEVEL) < ComposterBlock.READY;
	}

	/** The way the composter does it: the first layer always works, and a full one needs a second to turn into bone meal. */
	private static boolean compost(Act act, float chance) {
		BlockState composter = act.state();
		int layers = composter.getValue(ComposterBlock.LEVEL);
		if (layers == ComposterBlock.READY - 1) {
			// Full, but not done yet. The click is still ours, or a hungry player would start to eat what they hold.
			return false;
		}
		boolean added = layers == 0 || act.player.getRandom().nextFloat() < chance;
		if (added) {
			act.level.setBlock(act.pos(), composter.setValue(ComposterBlock.LEVEL, layers + 1), 3);
			if (layers + 1 == ComposterBlock.READY - 1) {
				act.level.scheduleTick(act.pos(), composter.getBlock(), 20);
			}
		}
		act.level.levelEvent(1500, act.pos(), added ? 1 : 0);
		act.consume();
		return true;
	}
}

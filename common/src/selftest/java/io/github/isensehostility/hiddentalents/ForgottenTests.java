package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

final class ForgottenTests {
	private ForgottenTests() {
	}

	static void register() {
		for (String item : new String[] {"poisonous_potato", "dead_bush"}) {
			test(item + ".compost", stage -> {
				BlockPos composter = stage.at(0, 0, 2);
				stage.set(composter, "composter");
				stage.hold(item, 64);
				stage.useOn(composter);
				stage.equal("layers after the first", 1, stage.state(composter).getValue(ComposterBlock.LEVEL));
				stage.equal("left", 63, stage.count(item));
				for (int i = 0; i < 62 && stage.state(composter).getValue(ComposterBlock.LEVEL) < 7; i++) {
					stage.useOn(composter);
				}
				stage.equal("layers in the end", 7, stage.state(composter).getValue(ComposterBlock.LEVEL));
				int left = stage.count(item);
				stage.useOn(composter);
				stage.player.getFoodData().setFoodLevel(10);
				stage.check("nobody eats while it's full", !stage.useOn(composter));
				stage.equal("left after using a full one", left, stage.count(item));
			}).after(25, stage -> stage.equal("bone meal is ready", 8, stage.state(stage.at(0, 0, 2)).getValue(ComposterBlock.LEVEL)));
		}

		test("poisonous_potato.plant", stage -> {
			BlockPos farmland = stage.at(0, -1, 2);
			stage.set(farmland, "farmland");
			stage.hold("poisonous_potato", 2);
			stage.useOn(farmland, Direction.NORTH);
			stage.equal("after clicking its side", "air", stage.block(farmland.above()));
			stage.useOn(farmland);
			stage.equal("planted", "potatoes", stage.block(farmland.above()));
			stage.useOn(farmland);
			stage.equal("left", 1, stage.count("poisonous_potato"));
		});

		test("poisonous_potato.stink_trap", stage -> {
			Mob theirs = stage.summon("cow", 1, 0, 2);
			Mob wild = stage.summon("cow", -1, 0, 2);
			stage.protectEast(1);
			stage.hold("poisonous_potato", 5);
			stage.sneak(true);
			stage.useOn(stage.at(0, -1, 2));
			stage.check("a cow on protected land isn't poisoned", !Compat.hasEffect(theirs, "poison"));
			stage.check("one outside is", Compat.hasEffect(wild, "poison"));
			// It may not stay there.
			theirs.setPos(stage.middle(0, 0, 2));
		}).after(20, stage -> stage.check("until it comes out", stage.mobs().stream().allMatch(mob -> Compat.hasEffect(mob, "poison"))));

		test("poisonous_potato.stink_trap", stage -> {
			stage.summon("cow", 1, 0, 4);
			stage.summon("cow", 0, 0, 8);
			stage.summon("wither", 0, 0, 3);
			stage.hold("poisonous_potato", 2);
			stage.useOn(stage.at(0, -1, 3));
			stage.equal("left without sneaking", 2, stage.count("poisonous_potato"));
			stage.sneak(true);
			stage.useOn(stage.at(0, -1, 3));
			// The button is still down.
			stage.useOn(stage.at(0, -1, 3));
			stage.equal("left", 1, stage.count("poisonous_potato"));
		}).after(15, stage -> {
			for (Mob mob : stage.mobs()) {
				boolean near = mob.distanceTo(stage.player) < 6 && !Compat.id(mob.getType()).equals("wither");
				stage.equal(Compat.id(mob.getType()) + (near ? " in" : " outside of") + " the cloud is poisoned", near, Compat.hasEffect(mob, "poison"));
			}
			stage.check("the player isn't", !Compat.hasEffect(stage.player, "poison"));
		}).after(300, stage -> stage.summon("pig", 0, 0, 3)).after(15, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check("the cloud is gone after 15 seconds", !(Compat.id(mob.getType()).equals("pig") && Compat.hasEffect(mob, "poison")));
			}
		});

		test("dead_bush.kindling", stage -> {
			for (String block : new String[] {"campfire", "soul_campfire"}) {
				BlockPos campfire = stage.at(0, 0, 2);
				stage.set(campfire, Compat.block(block).defaultBlockState().setValue(BlockStateProperties.LIT, false));
				stage.hold("dead_bush", 5);
				stage.useOn(campfire);
				stage.check(block + " is lit", stage.state(campfire).getValue(BlockStateProperties.LIT));
				stage.check(block + " has no tall smoke yet", !stage.state(campfire).getValue(BlockStateProperties.SIGNAL_FIRE));
				stage.useOn(campfire);
				stage.check(block + " has tall smoke", stage.state(campfire).getValue(BlockStateProperties.SIGNAL_FIRE));
				stage.useOn(campfire);
				stage.equal("left", 3, stage.count("dead_bush"));
				stage.set(campfire, Compat.block(block).defaultBlockState().setValue(BlockStateProperties.LIT, false).setValue(BlockStateProperties.WATERLOGGED, true));
				stage.useOn(campfire);
				stage.check(block + " under water stays out", !stage.state(campfire).getValue(BlockStateProperties.LIT));
			}
		});

		test("dead_bush.goat_snack", stage -> {
			Mob goat = stage.summon("goat", 0, 0, 2);
			stage.hold("dead_bush", 5);
			for (int i = 0; i < 3; i++) {
				stage.useOn(goat);
			}
			stage.equal("left", 3, stage.count("dead_bush"));
			stage.equal("message", "This goat has no horns left", stage.message());
			goat.discard();
			Mob kid = stage.summon("goat", 0, 0, 2);
			kid.setBaby(true);
			stage.useOn(kid);
			stage.equal("left after feeding a kid", 3, stage.count("dead_bush"));
		}).after(2, stage -> stage.equal("horns", 2, stage.dropped("goat_horn")));

		test("rabbit_hide.hare_steps", stage -> {
			stage.hold("rabbit_hide", 5);
			stage.use();
			stage.use();
			stage.equal("left", 4, stage.count("rabbit_hide"));
			stage.check("Jump Boost II", stage.has(stage.player, "jump_boost", 2));
			stage.check("Speed", stage.has(stage.player, "speed", 1));
		});

		test("rabbit_hide.patch", stage -> {
			ItemStack boots = wear(stage, EquipmentSlot.FEET, "leather_boots", 10);
			ItemStack tunic = wear(stage, EquipmentSlot.CHEST, "leather_chestplate", 40);
			ItemStack helmet = wear(stage, EquipmentSlot.HEAD, "iron_helmet", 100);
			stage.sneak(true);
			stage.hold("rabbit_hide", 5);
			stage.use();
			stage.equal("wear of the tunic", 15, tunic.getDamageValue());
			stage.use();
			stage.use();
			stage.equal("wear of all leather", 0, tunic.getDamageValue() + boots.getDamageValue());
			stage.use();
			stage.equal("left", 2, stage.count("rabbit_hide"));
			stage.equal("wear of the iron helmet", 100, helmet.getDamageValue());
			stage.check("no hare steps", !Compat.hasEffect(stage.player, "jump_boost"));
		});

		test("armadillo_scute.curl_up", stage -> {
			stage.hold("armadillo_scute", 1);
			stage.use();
			stage.check("Resistance IV", stage.has(stage.player, "resistance", 4));
			stage.check("slow", Compat.hasEffect(stage.player, "slowness"));
			stage.equal("left", 1, stage.count("armadillo_scute"));
			Compat.removeEffect(stage.player, "resistance");
			stage.use();
			stage.check("has to rest", !Compat.hasEffect(stage.player, "resistance"));
			stage.equal("message", "Not ready yet: 40 s left", stage.message());
		});

		test("armadillo_scute.armor_plate", stage -> {
			ItemStack chestplate = wear(stage, EquipmentSlot.CHEST, "diamond_chestplate", 60);
			stage.sneak(true);
			stage.hold("armadillo_scute", 5);
			stage.use();
			stage.equal("wear", 10, chestplate.getDamageValue());
			stage.use();
			stage.use();
			stage.equal("wear in the end", 0, chestplate.getDamageValue());
			stage.equal("left", 3, stage.count("armadillo_scute"));
		});
	}

	private static ItemStack wear(Stage stage, EquipmentSlot slot, String item, int damage) {
		ItemStack piece = Compat.stack(item, 1);
		piece.setDamageValue(damage);
		stage.player.setItemSlot(slot, piece);
		return piece;
	}
}

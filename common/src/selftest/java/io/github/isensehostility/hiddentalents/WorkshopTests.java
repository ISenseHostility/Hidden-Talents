package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import java.util.UUID;
import java.util.function.UnaryOperator;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.block.state.properties.WallSide;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

final class WorkshopTests {
	private WorkshopTests() {
	}

	static void register() {
		fletchingTable();
		furnaceMinecart();
		brush();
		heavyCore();
	}

	private static void fletchingTable() {
		test("fletching_table.carve", stage -> {
			BlockPos table = stage.at(0, 0, 2);
			stage.set(table, "fletching_table");
			stage.hold("flint", 5);
			stage.carry("stick", 2);
			stage.carry("feather", 2);
			stage.useOn(table);
			stage.equal("arrows", 6, stage.count("arrow"));
			stage.useOn(table);
			stage.equal("arrows after the second time", 12, stage.count("arrow"));
			stage.equal("sticks and feathers left", 0, stage.count("stick") + stage.count("feather"));

			stage.useOn(table);
			stage.equal("message", "You also need a stick and a feather", stage.message());
			stage.carry("feather", 1);
			stage.useOn(table);
			stage.equal("message", "You also need a stick", stage.message());
			stage.equal("feathers left", 1, stage.count("feather"));
			stage.player.getInventory().clearContent();
			stage.hold("flint", 3);
			stage.carry("stick", 1);
			stage.useOn(table);
			stage.equal("message", "You also need a feather", stage.message());
			stage.equal("sticks left", 1, stage.count("stick"));
			stage.equal("flint left", 3, stage.count("flint"));
			stage.equal("arrows out of nothing", 0, stage.count("arrow"));
		});

		test("fletching_table.tip", stage -> {
			BlockPos table = stage.at(0, 0, 2);
			stage.set(table, "fletching_table");
			stage.carry("arrow", 20);
			stage.hold(potion(stage, "potion", "swiftness", 1));
			stage.useOn(table);
			stage.equal("arrows left", 4, stage.count("arrow"));
			stage.equal("bottles", 1, stage.count("glass_bottle"));
			stage.equal("potions left", 0, stage.count("potion"));
			stage.check("16 arrows of swiftness", ItemStack.matches(potion(stage, "tipped_arrow", "swiftness", 16), Act.find(stage.player, "tipped_arrow")));

			stage.player.getInventory().clearContent();
			stage.carry("arrow", 4);
			stage.hold(potion(stage, "potion", "strong_harming", 1));
			stage.useOn(table);
			stage.equal("arrows left of 4", 0, stage.count("arrow"));
			stage.check("4 arrows of harming", ItemStack.matches(potion(stage, "tipped_arrow", "strong_harming", 4), Act.find(stage.player, "tipped_arrow")));

			stage.player.getInventory().clearContent();
			stage.hold(potion(stage, "potion", "swiftness", 1));
			stage.useOn(table);
			stage.equal("message", "You carry no arrows to tip", stage.message());
			stage.equal("potions left without arrows", 1, stage.count("potion"));

			stage.carry("arrow", 20);
			for (ItemStack other : new ItemStack[] {potion(stage, "potion", "water", 1), potion(stage, "potion", "awkward", 1), potion(stage, "splash_potion", "swiftness", 1)}) {
				String what = "arrows left after trying a " + Compat.id(other.getItem());
				stage.hold(other);
				stage.useOn(table);
				stage.equal(what, 20, stage.count("arrow"));
			}
		});

		test("fletching_table.spectral", stage -> {
			BlockPos table = stage.at(0, 0, 2);
			stage.set(table, "fletching_table");
			stage.hold("glowstone_dust", 5);
			stage.carry("arrow", 5);
			stage.useOn(table);
			stage.equal("spectral arrows", 2, stage.count("spectral_arrow"));
			stage.equal("arrows left", 3, stage.count("arrow"));
			stage.useOn(table);
			stage.useOn(table);
			stage.equal("message", "You also need 2 arrows", stage.message());
			stage.equal("spectral arrows in the end", 4, stage.count("spectral_arrow"));
			stage.equal("arrows left in the end", 1, stage.count("arrow"));
			stage.equal("dust left", 3, stage.count("glowstone_dust"));
		});

		restring("bow", 96);
		restring("crossbow", 116);
		restring("fishing_rod", 16);

		test("fletching_table.restring", stage -> {
			BlockPos table = stage.at(0, 0, 2);
			stage.set(table, "fletching_table");
			ItemStack bow = stage.hold("bow", 1);
			bow.setDamageValue(200);
			stage.useOn(table);
			stage.equal("message", "You also need a piece of string", stage.message());
			stage.equal("wear without string", 200, bow.getDamageValue());
			stage.carry("string", 5);
			ItemStack sword = stage.hold("iron_sword", 1);
			sword.setDamageValue(100);
			stage.useOn(table);
			stage.equal("wear of a sword", 100, sword.getDamageValue());
			stage.equal("string left after trying a sword", 5, stage.count("string"));
		});
	}

	private static void restring(String item, int quarter) {
		test("fletching_table.restring", stage -> {
			BlockPos table = stage.at(0, 0, 2);
			stage.set(table, "fletching_table");
			stage.carry("string", 5);
			ItemStack tool = stage.hold(item, 1);
			tool.setDamageValue(quarter + 10);
			stage.useOn(table);
			stage.equal("wear of the " + item, 10, tool.getDamageValue());
			stage.equal("string left", 4, stage.count("string"));
			stage.useOn(table);
			stage.equal("wear of the " + item + " in the end", 0, tool.getDamageValue());
			stage.useOn(table);
			stage.equal("string left in the end", 3, stage.count("string"));
		});
	}

	private static void furnaceMinecart() {
		test("furnace_minecart.smelt", stage -> {
			Entity cart = stage.spawn("furnace_minecart", 0, 0, 2);
			stage.hold("raw_iron", 20);
			stage.carry("coal", 1);
			stage.carry("charcoal", 1);
			stage.useOn(cart);
			stage.equal("raw iron left", 12, stage.count("raw_iron"));
			stage.equal("ingots", 8, stage.count("iron_ingot"));
			stage.equal("coal left", 1, stage.count("coal") + stage.count("charcoal"));
			stage.useOn(cart);
			stage.equal("charcoal and coal left", 0, stage.count("coal") + stage.count("charcoal"));
			stage.useOn(cart);
			stage.equal("message", "You also need coal or charcoal", stage.message());
			stage.equal("raw iron left without coal", 4, stage.count("raw_iron"));
			stage.carry("coal", 2);
			stage.useOn(cart);
			stage.equal("raw iron left in the end", 0, stage.count("raw_iron"));
			stage.equal("ingots in the end", 20, stage.count("iron_ingot"));
			stage.equal("coal left in the end", 1, stage.count("coal"));

			stage.hold("porkchop", 3);
			stage.useOn(cart);
			stage.equal("cooked", 3, stage.count("cooked_porkchop"));
		});

		test("furnace_minecart.smelt", stage -> {
			Entity cart = stage.spawn("furnace_minecart", 0, 0, 2);
			stage.carry("coal", 5);
			for (String item : new String[] {"dirt", "iron_pickaxe", "golden_helmet", "iron_horse_armor"}) {
				stage.hold(item, 1);
				stage.useOn(cart);
				stage.equal(item + " left", 1, stage.count(item));
				stage.equal("coal left after trying " + item, 5, stage.count("coal"));
			}
			// As fuel, the way it has always been.
			stage.hold("charcoal", 2);
			stage.useOn(cart);
			stage.equal("charcoal left", 1, stage.count("charcoal"));
			stage.equal("coal left", 5, stage.count("coal"));
		});

		test("furnace_minecart.coal_block", stage -> {
			for (int z = 2; z <= 8; z++) {
				stage.set(stage.at(0, 0, z), "rail");
			}
			Entity cart = stage.spawn("furnace_minecart", 0, 0, 2);
			stage.hold("coal_block", 3);
			stage.useOn(cart);
			// An empty one has room for eight pieces. If more were left to fill, it would take the ninth now.
			stage.equal("blocks left", 2, stage.count("coal_block"));
			stage.equal("coal given back", 1, stage.count("coal"));
			stage.equal("in the hand", "coal_block", Compat.id(stage.player.getMainHandItem().getItem()));
			stage.useOn(cart);
			stage.equal("message", "This minecart can't take any more coal", stage.message());
			stage.equal("blocks left after filling a full one", 2, stage.count("coal_block"));
			stage.hold("coal", 5);
			stage.useOn(cart);
			stage.equal("coal in the hand after trying to add some", 5, stage.player.getMainHandItem().getCount());
		}).after(20, stage -> {
			double z = stage.level.getEntitiesOfClass(Entity.class, new AABB(stage.at(0, 0, 0)).inflate(12), e -> Compat.id(e.getType()).equals("furnace_minecart")).get(0).getZ();
			stage.check("it drives off, but got only as far as " + (z - stage.middle(0, 0, 2).z), z - stage.middle(0, 0, 2).z > 2);
		});

		test("furnace_minecart.coal_block", stage -> {
			Entity cart = stage.spawn("furnace_minecart", 0, 0, 2);
			stage.hold("coal", 5);
			for (int i = 0; i < 5; i++) {
				stage.useOn(cart);
			}
			stage.equal("coal left", 0, stage.count("coal"));
			stage.hold("coal_block", 1);
			stage.useOn(cart);
			stage.equal("coal given back when three pieces fit", 6, stage.count("coal"));
			stage.equal("blocks left", 0, stage.count("coal_block"));

			stage.player.getInventory().clearContent();
			stage.player.getAbilities().instabuild = true;
			stage.hold("coal_block", 1);
			stage.useOn(stage.spawn("furnace_minecart", 2, 0, 2));
			stage.equal("blocks left in creative mode", 1, stage.count("coal_block"));
			stage.equal("coal given back in creative mode", 0, stage.count("coal"));
		});

		test("furnace_minecart.whistle", stage -> {
			Entity cart = stage.spawn("furnace_minecart", 0, 0, 2);
			Mob east = stage.summon("husk", 7, 0, 2);
			Mob south = stage.summon("husk", 0, 0, 7);
			Mob far = stage.summon("husk", -8, 0, 6);
			Mob wither = stage.summon("wither", -3, 0, 2);
			Mob pet = tame(stage, "wolf", 0, 0, 4);
			Mob mount = stage.summon("pig", 3, 0, 4);
			stage.seat(mount, stage.player);
			stage.hold(ItemStack.EMPTY);
			stage.useOn(cart);
			stage.equal("push without sneaking", Vec3.ZERO, east.getDeltaMovement());
			stage.sneak(true);
			stage.hold("dirt", 1);
			stage.useOn(cart);
			stage.equal("push with something in the hand", Vec3.ZERO, east.getDeltaMovement());
			stage.hold(ItemStack.EMPTY);
			stage.useOn(cart);
			stage.check("one is pushed to the east: " + east.getDeltaMovement(), near(east.getDeltaMovement(), 0.9, 0.3, 0));
			stage.check("one is pushed to the south: " + south.getDeltaMovement(), near(south.getDeltaMovement(), 0, 0.3, 0.9));
			for (Mob other : new Mob[] {far, wither, pet, mount}) {
				stage.equal("push of the " + Compat.id(other.getType()), Vec3.ZERO, other.getDeltaMovement());
			}
			Vec3 before = east.getDeltaMovement();
			stage.useOn(cart);
			stage.equal("message", "Not ready yet: 3 s left", stage.message());
			stage.equal("push while resting", before, east.getDeltaMovement());
			east.setNoAi(false);
		}).after(12, stage -> {
			double east = stage.mobs().stream().mapToDouble(Mob::getX).max().orElse(0) - stage.middle(7, 0, 2).x;
			stage.check("the husk gets out of the way, but only moved " + east, east > 2);
		});
	}

	private static void brush() {
		test("brush.clean", stage -> {
			BlockPos pos = stage.at(0, 0, 2);
			ItemStack brush = stage.hold("brush", 1);
			int wear = 0;
			for (String stone : new String[] {"cobblestone", "stone_brick"}) {
				String block = stone.equals("stone_brick") ? "stone_bricks" : stone;
				clean(stage, pos, "mossy_" + block, block, state -> state);
				clean(stage, pos, "mossy_" + stone + "_stairs", stone + "_stairs", state -> state
					.setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST).setValue(BlockStateProperties.HALF, Half.TOP).setValue(BlockStateProperties.WATERLOGGED, true));
				clean(stage, pos, "mossy_" + stone + "_slab", stone + "_slab", state -> state.setValue(BlockStateProperties.SLAB_TYPE, SlabType.DOUBLE));
				clean(stage, pos, "mossy_" + stone + "_wall", stone + "_wall", state -> state
					.setValue(BlockStateProperties.UP, false).setValue(BlockStateProperties.EAST_WALL, WallSide.TALL).setValue(BlockStateProperties.WEST_WALL, WallSide.TALL));
				wear += 4;
				stage.equal("wear of the brush", wear, brush.getDamageValue());
			}
			clean(stage, pos, "infested_mossy_stone_bricks", "infested_stone_bricks", state -> state);
			stage.useOn(pos);
			stage.set(pos, "cobblestone");
			stage.useOn(pos);
			stage.equal("clean cobblestone turns into", "cobblestone", stage.block(pos));
			stage.equal("wear after brushing clean blocks", 9, brush.getDamageValue());
		}).after(2, stage -> {
			stage.equal("moss carpets", 9, stage.dropped("moss_carpet"));
			stage.equal("silverfish", 0, stage.mobs().size());
		});

		test("brush.sift", stage -> {
			BlockPos pos = stage.at(0, 0, 2);
			ItemStack brush = stage.hold("brush", 1);
			for (String block : new String[] {"suspicious_gravel", "suspicious_sand", "sand"}) {
				stage.set(pos, block);
				stage.useOn(pos);
				stage.equal(block + " turns into", block, stage.block(pos));
			}
			stage.set(pos, "gravel");
			stage.useOn(pos);
			stage.equal("gravel turns into", "sand", stage.block(pos));
			stage.useOn(pos);
			stage.equal("wear", 1, brush.getDamageValue());
		}).after(2, stage -> stage.equal("flint", 1, stage.dropped("flint")));

		test("brush.groom", stage -> {
			ItemStack brush = stage.hold("brush", 1);
			Mob stray = stage.summon("cat", 2, 0, 2);
			stray.setHealth(1);
			stage.useOn(stray);
			stage.equal("health of a stray cat", 1F, stray.getHealth());
			Mob wolf = tame(stage, "wolf", 0, 0, 2);
			stage.useOn(wolf);
			stage.equal("wear after grooming a healthy wolf", 0, brush.getDamageValue());
			wolf.setHealth(3);
			stage.useOn(wolf);
			stage.equal("health", 11F, wolf.getHealth());
			stage.equal("wear", 1, brush.getDamageValue());
			stage.useOn(wolf);
			stage.equal("message", "Not ready yet: 30 s left", stage.message());
			stage.equal("health while resting", 11F, wolf.getHealth());
			stage.equal("wear while resting", 1, brush.getDamageValue());
		}).after(2, stage -> stage.equal("string from a wolf and a stray", 0, stage.dropped("string")));

		test("brush.groom", stage -> {
			stage.hold("brush", 1);
			stage.useOn(summonFor(UUID.randomUUID(), stage, "cat", 0));
			stage.useOn(tame(stage, "cat", 2, 0, 2));
			stage.useOn(tame(stage, "cat", -2, 0, 2));
		}).after(2, stage -> stage.equal("string from two cats of your own and one of someone else", 1, stage.dropped("string")));

		test("brush.groom", stage -> {
			stage.hold("brush", 1);
			Mob other = summonFor(UUID.randomUUID(), stage, "horse", -2);
			Mob own = summonFor(stage.player.getUUID(), stage, "horse", 2);
			other.setHealth(5);
			own.setHealth(5);
			stage.sneak(true);
			stage.useOn(own);
			stage.equal("message after grooming your own horse", "", stage.message());
			HiddenTalents.serverStopped();
			stage.useOn(other);
			stage.equal("health of someone else's horse", 5F, other.getHealth());
			stage.equal("message", "This animal doesn't belong to you", stage.message());
			stage.equal("health of your own horse", 13F, own.getHealth());
		});

		test("brush.groom", stage -> {
			// Nobody owns a camel, so a hurt one can be ridden with any item in the hand.
			ItemStack brush = stage.hold("brush", 1);
			Mob camel = stage.summon("camel", 0, 0, 2);
			camel.setHealth(5);
			stage.useOn(camel);
			stage.equal("message", "", stage.message());
			stage.equal("health of a camel", 5F, camel.getHealth());
			stage.equal("wear", 0, brush.getDamageValue());
		});
	}

	private static void clean(Stage stage, BlockPos pos, String mossy, String clean, UnaryOperator<BlockState> shape) {
		stage.set(pos, shape.apply(Compat.block(mossy).defaultBlockState()));
		stage.useOn(pos);
		stage.equal(mossy + " turns into", shape.apply(Compat.block(clean).defaultBlockState()), stage.state(pos));
	}

	private static void heavyCore() {
		test("heavy_core.slam", stage -> {
			Mob theirs = stage.summon("cow", 3, 0, 0);
			Mob wild = stage.summon("cow", -3, 0, 0);
			stage.protectEast(2);
			stage.hold("heavy_core", 1);
			stage.sneak(true);
			stage.useOn(stage.at(0, -1, 0));
			stage.check("a cow on protected land isn't hurt", theirs.getHealth() == theirs.getMaxHealth());
			stage.check("or thrown into the air", theirs.getDeltaMovement().y < 0.1);
			stage.check("one outside is", wild.getHealth() < wild.getMaxHealth());
		});

		test("heavy_core.slam", stage -> {
			BlockPos floor = stage.at(0, -1, 2);
			Mob near = stage.summon("iron_golem", 2, 0, 6);
			Mob far = stage.summon("iron_golem", 0, 0, 8);
			Mob wither = stage.summon("wither", -2, 0, 3);
			Mob wolf = tame(stage, "wolf", 0, 0, 4);
			Mob mount = stage.summon("pig", 2, 0, 3);
			stage.seat(mount, stage.player);
			float strong = wither.getHealth();
			float healthy = wolf.getHealth();
			stage.hold("heavy_core", 5);
			stage.sneak(true);
			stage.useOn(floor);
			stage.equal("health", 94F, near.getHealth());
			stage.check("it is thrown into the air: " + near.getDeltaMovement(), near.getDeltaMovement().y > 0.6);
			stage.equal("health further away", 100F, far.getHealth());
			stage.equal("speed further away", Vec3.ZERO, far.getDeltaMovement());
			stage.equal("health of the wither", strong, wither.getHealth());
			stage.equal("health of your own wolf", healthy, wolf.getHealth());
			stage.equal("speed of your own wolf", Vec3.ZERO, wolf.getDeltaMovement());
			stage.equal("speed of what a player rides", Vec3.ZERO, mount.getDeltaMovement());
			stage.useOn(floor);
			stage.equal("message", "Not ready yet: 8 s left", stage.message());
			stage.equal("above the ground", "air", stage.block(floor.above()));
			stage.equal("cores left", 5, stage.count("heavy_core"));
		}).after(20, stage -> {
			// By now, the golem could be hurt again.
			stage.useOn(stage.at(0, -1, 2));
			stage.check("health while resting", stage.mobs().stream().anyMatch(mob -> mob.getHealth() == 94));
		}).after(145, stage -> {
			stage.useOn(stage.at(0, -1, 2));
			stage.check("health after the second time", stage.mobs().stream().anyMatch(mob -> mob.getHealth() == 88));
		});

		test("heavy_core.slam", stage -> {
			// Into the grass from its side is still down to the ground.
			Mob golem = stage.summon("iron_golem", 2, 0, 3);
			BlockPos grass = stage.at(0, 0, 2);
			stage.set(grass, "short_grass");
			stage.hold("heavy_core", 5);
			stage.sneak(true);
			stage.useOn(grass, Direction.NORTH);
			stage.equal("health", 94F, golem.getHealth());
			stage.equal("where the grass is", "short_grass", stage.block(grass));

			// The upper half of tall grass is a block away from the ground, but the shockwave isn't.
			HiddenTalents.serverStopped();
			golem.discard();
			Mob edge = stage.summon("iron_golem", 5, 0, -3);
			BlockPos tall = stage.at(5, 0, -8);
			stage.set(tall.below(), "dirt");
			stage.set(tall, "tall_grass");
			stage.set(tall.above(), Compat.block("tall_grass").defaultBlockState().setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER));
			stage.useOn(tall.above(), Direction.SOUTH);
			stage.equal("health 5 blocks from tall grass", 94F, edge.getHealth());
			stage.equal("where the tall grass is", "tall_grass", stage.block(tall.above()));

			// Everywhere else, it can be placed like before.
			HiddenTalents.serverStopped();
			BlockPos vine = stage.at(-6, 4, 2);
			stage.set(vine.south(), "stone");
			stage.set(vine, Compat.block("vine").defaultBlockState().setValue(BlockStateProperties.SOUTH, true));
			stage.useOn(vine, Direction.NORTH);
			stage.equal("instead of the vine up on a wall", "heavy_core", stage.block(vine));
			BlockPos chest = stage.at(-2, 0, 2);
			stage.set(chest, "chest");
			stage.useOn(chest);
			stage.equal("on the chest", "heavy_core", stage.block(chest.above()));
			BlockPos wall = stage.at(-4, 1, 2);
			stage.set(wall, "stone");
			stage.useOn(wall, Direction.NORTH);
			stage.equal("at the wall", "heavy_core", stage.block(wall.north()));
			stage.sneak(false);
			BlockPos floor = stage.at(3, -1, 0);
			stage.useOn(floor);
			stage.equal("on the ground without sneaking", "heavy_core", stage.block(floor.above()));
			stage.equal("cores left", 1, stage.count("heavy_core"));
		});

		test("heavy_core.slam", stage -> stage.summon("husk", 0, 0, 4).setNoAi(false)).after(5, stage -> {
			stage.hold("heavy_core", 1);
			stage.sneak(true);
			stage.useOn(stage.at(0, -1, 2));
		}).after(8, stage -> {
			double height = stage.mobs().get(0).getY() - stage.at(0, 0, 0).getY();
			stage.check("height of the husk: " + height, height > 2.5 && height < 3);
		}).after(30, stage -> {
			stage.check("the husk has landed", stage.mobs().get(0).onGround());
			stage.equal("health of the husk after the fall", 14F, stage.mobs().get(0).getHealth());
		});

		test("heavy_core.anchor", stage -> {
			stage.hold("heavy_core", 1);
			stage.passive();
			stage.equal("resistance with it in the main hand", 0.0, stage.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
			stage.hold(ItemStack.EMPTY);
			stage.offhand("heavy_core");
			stage.passive();
			stage.equal("resistance", 1.0, stage.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
			stage.equal("resistance to explosions", 1, resistances(stage));
			stage.player.setItemInHand(InteractionHand.OFF_HAND, ItemStack.EMPTY);
			stage.carry("heavy_core", 1);
			for (int i = 0; i < 5; i++) {
				stage.player.tickCount++;
				HiddenTalents.playerTick(stage.player);
			}
			stage.equal("resistance 5 ticks after putting it away", 0.0, stage.player.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
			stage.equal("resistance to explosions after putting it away", 0, resistances(stage));
		});

		for (String[] step : new String[][] {{"damaged_anvil", "chipped_anvil"}, {"chipped_anvil", "anvil"}}) {
			test("heavy_core.smith", stage -> {
				BlockPos pos = stage.at(0, 0, 2);
				stage.hold("heavy_core", 1);
				stage.set(pos, Compat.block(step[0]).defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST));
				stage.useOn(pos);
				stage.equal(step[0] + " turns into", Compat.block(step[1]).defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST), stage.state(pos));
				stage.set(pos, "damaged_anvil");
				stage.useOn(pos);
				stage.equal("the next one stays", "damaged_anvil", stage.block(pos));
				stage.equal("message", "Not ready yet: 5:00 left", stage.message());
				stage.equal("cores left", 1, stage.count("heavy_core"));
			});
		}
	}

	/** How many of the attributes that a client is told about are at 1 because of a talent. The one against explosions has no name in every version. */
	private static int resistances(Stage stage) {
		return (int) stage.player.getAttributes().getSyncableAttributes().stream()
			.filter(attribute -> attribute.getBaseValue() == 0 && attribute.getValue() == 1 && !attribute.getModifiers().isEmpty()).count();
	}

	private static boolean near(Vec3 found, double x, double y, double z) {
		return found.distanceTo(new Vec3(x, y, z)) < 0.05;
	}

	/** A potion or a tipped arrow. A command can make them in every version, each in its own spelling. */
	private static ItemStack potion(Stage stage, String item, String potion, int count) {
		BlockPos chest = stage.at(7, 0, 7);
		stage.set(chest, "chest");
		String contents = Compat.hasItem("heavy_core") ? "[potion_contents={potion:\"minecraft:" + potion + "\"}]" : "{Potion:\"minecraft:" + potion + "\"}";
		command(stage, "item replace block " + chest.getX() + " " + chest.getY() + " " + chest.getZ() + " container.0 with minecraft:" + item + contents + " " + count);
		ItemStack made = ((Container) stage.level.getBlockEntity(chest)).removeItemNoUpdate(0);
		stage.check("made a " + item, Compat.id(made.getItem()).equals(item));
		return made;
	}

	private static Mob tame(Stage stage, String type, int x, int y, int z) {
		Mob pet = stage.summon(type, x, y, z);
		((TamableAnimal) pet).tame(stage.player);
		return pet;
	}

	/** An animal that belongs to someone. Only horses find a fake player that way, so use {@link #tame} for the others. */
	private static Mob summonFor(UUID owner, Stage stage, String type, int x) {
		Vec3 at = Vec3.atBottomCenterOf(stage.at(x, 0, 3));
		long most = owner.getMostSignificantBits();
		long least = owner.getLeastSignificantBits();
		command(stage, "summon minecraft:" + type + " " + at.x + " " + at.y + " " + at.z + " {NoAI:1b,Tame:1b,PersistenceRequired:1b,Owner:[I;"
			+ (int) (most >> 32) + "," + (int) most + "," + (int) (least >> 32) + "," + (int) least + "]}");
		return stage.mobs().stream().filter(mob -> Compat.id(mob.getType()).equals(type) && mob.distanceToSqr(at) < 0.1).findFirst().orElseThrow();
	}

	private static void command(Stage stage, String command) {
		var server = stage.level.getServer();
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), command);
	}
}

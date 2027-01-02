package io.github.isensehostility.hiddentalents;

import static io.github.isensehostility.hiddentalents.SelfTest.test;

import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

final class DeepDarkTests {
	private DeepDarkTests() {
	}

	static void register() {
		sculkVein();
		chiseledSoulshale();
		echoShard();
		discFragment();
		recoveryCompass();
	}

	private static void sculkVein() {
		test("sculk_vein.hush", stage -> {
			BlockPos shrieker = stage.at(0, 0, 2);
			stage.set(shrieker, Compat.block("sculk_shrieker").defaultBlockState().setValue(BlockStateProperties.CAN_SUMMON, true)
				.setValue(BlockStateProperties.WATERLOGGED, true));
			stage.hold("sculk_vein", 3);
			stage.useOn(shrieker);
			stage.check("it can't summon anymore", !stage.state(shrieker).getValue(BlockStateProperties.CAN_SUMMON));
			stage.check("it is still under water", stage.state(shrieker).getValue(BlockStateProperties.WATERLOGGED));
			stage.equal("left", 2, stage.count("sculk_vein"));
			stage.useOn(shrieker);
			stage.equal("left after using it on a harmless one", 2, stage.count("sculk_vein"));
			stage.equal("message", "This shrieker can't summon a warden", stage.message());
			// Anywhere else it's just a block.
			stage.useOn(stage.at(3, -1, 3));
			stage.equal("placed", "sculk_vein", stage.block(stage.at(3, 0, 3)));
		});

		test("sculk_vein.snare", stage -> {
			stage.hold("sculk_vein", 5);
			// One of each kind gets snared, then all of them get the same push.
			for (String type : new String[] {"cow", "ghast"}) {
				int y = type.equals("cow") ? 0 : 5;
				for (int z : new int[] {-6, 6}) {
					Entity mob = stage.spawn(type, -3, y, z);
					if (z > 0) {
						stage.useOn(mob);
						stage.useOn(mob);
						stage.check("Slowness VII for the " + type, stage.has((Mob) mob, "slowness", 7));
						// The others fly around and could be anywhere later on.
						mob.setCustomName(Component.literal("snared"));
					}
					mob.setDeltaMovement(1, 0.2, 0);
				}
			}
			stage.equal("left", 3, stage.count("sculk_vein"));

			TamableAnimal wolf = (TamableAnimal) stage.summon("wolf", 5, 0, 0);
			wolf.tame(stage.player);
			stage.useOn(wolf);
			stage.check("your own wolf stays free", !Compat.hasEffect(wolf, "slowness"));
			Mob wither = stage.summon("wither", 5, 0, 0);
			stage.useOn(wither);
			stage.check("the wither stays free", !Compat.hasEffect(wither, "slowness"));
			Mob mount = stage.summon("creeper", 5, 0, 3);
			stage.seat(mount, stage.player);
			stage.useOn(mount);
			stage.check("what a player sits on stays free", !Compat.hasEffect(mount, "slowness"));
			mount.discard();
			Mob allay = stage.summon("allay", 5, 0, 3);
			stage.useOn(allay);
			stage.equal("an allay takes it", "sculk_vein", Compat.id(allay.getMainHandItem().getItem()));
			stage.check("and stays free", !Compat.hasEffect(allay, "slowness"));
			allay.discard();
			stage.equal("left after the wolf, the wither, the mount and the allay", 2, stage.count("sculk_vein"));
			wither.discard();
			wolf.discard();
		}).after(20, stage -> {
			stage.equal("mobs", 4, stage.mobs().size());
			for (Mob mob : stage.mobs()) {
				boolean snared = mob.hasCustomName();
				double moved = mob.getX() - stage.middle(-3, 0, 0).x;
				String what = Compat.id(mob.getType()) + (snared ? " in the vein" : "") + " moved by " + moved;
				stage.check(what, snared ? moved < 0.3 : moved > 1.5);
				if (!snared) {
					// The ghast would fly out of sight and could come back later.
					mob.discard();
				}
			}
		}).after(110, stage -> {
			for (Mob mob : stage.mobs()) {
				stage.check("the vein is gone after 6 seconds", !Compat.hasEffect(mob, "slowness"));
				mob.setPos(stage.middle(-3, 5, Compat.id(mob.getType()).equals("cow") ? -4 : 4));
				mob.setDeltaMovement(1, 0, 0);
			}
		}).after(10, stage -> {
			for (Mob mob : stage.mobs()) {
				double moved = mob.getX() - stage.middle(-3, 0, 0).x;
				stage.check(Compat.id(mob.getType()) + " is free again and moved by " + moved, moved > 1.5);
			}
			stage.equal("mobs that were in a vein", 2, stage.mobs().size());
			for (Mob mob : stage.mobs()) {
				stage.useOn(mob);
				stage.check("a second vein holds the " + Compat.id(mob.getType()), stage.has(mob, "slowness", 7));
			}
		});
	}

	private static void chiseledSoulshale() {
		test("chiseled_soulshale.hymn", stage -> {
			BlockPos singer = stage.at(0, 0, 2);
			stage.set(singer, "chiseled_soulshale");
			Mob cow = stage.summon("cow", 2, 0, 2);
			ServerPlayer near = someone(stage, 0, 12, 2);
			ServerPlayer far = someone(stage, 0, 14, 2);
			stage.hold("stick", 1);
			stage.useOn(singer);
			stage.check("not with something in the hand", !Compat.hasEffect(stage.player, "regeneration"));
			stage.hold(ItemStack.EMPTY);
			together(stage, () -> stage.useOn(singer), near, far);
			stage.check("Regeneration II", stage.has(stage.player, "regeneration", 2));
			stage.equal("for 10 seconds", 10 * 20, stage.player.getActiveEffects().iterator().next().getDuration());
			stage.check("for someone else nearby", stage.has(near, "regeneration", 2));
			stage.check("not for someone far away", !Compat.hasEffect(far, "regeneration"));
			stage.check("not for a cow", !Compat.hasEffect(cow, "regeneration"));
			Compat.removeEffect(stage.player, "regeneration");
			stage.useOn(singer);
			stage.check("has to rest", !Compat.hasEffect(stage.player, "regeneration"));
			stage.equal("message", "Not ready yet: 1:00 left", stage.message());
			// It sings on for a while and shouldn't mind that the block is gone. Something wrong with the song would stop the server.
			stage.set(singer, "air");
		}).after(50, stage -> {
		});

		test("chiseled_soulshale.lullaby", stage -> {
			BlockPos singer = stage.at(0, 0, 2);
			stage.set(singer, "chiseled_soulshale");
			Warden near = (Warden) stage.spawn("warden", 0, 31, 2);
			Warden far = (Warden) stage.spawn("warden", 0, 34, 2);
			// Not the player: the fake ones of some loaders can't be anyone's target.
			Mob villager = stage.summon("villager", 2, 0, 2);
			Mob cow = stage.summon("cow", 4, 0, 2);
			stage.sneak(true);
			stage.hold(ItemStack.EMPTY);
			stage.useOn(singer);
			stage.equal("message", "There is no angry warden within 32 blocks", stage.message());
			// As if that was a while ago, so that the next message doesn't have to wait for this one.
			HiddenTalents.serverStopped();

			for (Warden warden : new Warden[] {near, far}) {
				warden.increaseAngerAt(villager, 120, false);
				warden.increaseAngerAt(cow, 100, false);
				warden.setAttackTarget(villager);
				stage.check("the warden is angry", warden.getEntityAngryAt().isPresent() && warden.getTarget() == villager);
			}
			stage.useOn(singer);
			stage.equal("its anger at the villager", 0, near.getAngerManagement().getActiveAnger(villager));
			stage.equal("its anger at the cow", 0, near.getAngerManagement().getActiveAnger(cow));
			stage.check("it is after nobody", near.getTarget() == null && near.getEntityAngryAt().isEmpty());
			stage.equal("the anger of the one far away", 120, far.getAngerManagement().getActiveAnger(villager));

			near.increaseAngerAt(villager, 120, false);
			stage.useOn(singer);
			stage.equal("its anger while the singer rests", 120, near.getAngerManagement().getActiveAnger(villager));
			stage.equal("message while the singer rests", "Not ready yet: 1:00 left", stage.message());
			stage.check("no hymn", !Compat.hasEffect(stage.player, "regeneration"));
		}).after(50, stage -> {
		});

		test("chiseled_soulshale.bottle_voice", stage -> {
			BlockPos singer = stage.at(0, 0, 2);
			stage.set(singer, "chiseled_soulshale");
			stage.hold("glass_bottle", 5);
			stage.player.giveExperiencePoints(24);
			stage.useOn(singer);
			stage.equal("points after one", 12, stage.player.totalExperience);
			stage.equal("level after one", 1, stage.player.experienceLevel);
			stage.equal("points in the bar", 5, Math.round(stage.player.experienceProgress * 9));
			stage.useOn(singer);
			stage.equal("points after two", 0, stage.player.totalExperience + stage.player.experienceLevel);
			stage.equal("full bottles", 2, stage.count("experience_bottle"));
			stage.player.giveExperiencePoints(11);
			stage.useOn(singer);
			stage.equal("points if they aren't enough", 11, stage.player.totalExperience);
			stage.equal("message", "You need 12 experience points for this", stage.message());
			stage.equal("empty bottles", 3, stage.count("glass_bottle"));

			// After enchanting something, the total has nothing to do with what is left. Only the bar counts.
			stage.player.setExperiencePoints(0);
			stage.player.setExperienceLevels(0);
			stage.player.totalExperience = 500;
			stage.useOn(singer);
			stage.equal("full bottles without any levels", 2, stage.count("experience_bottle"));
			stage.player.setExperienceLevels(30);
			stage.player.totalExperience = 0;
			stage.useOn(singer);
			stage.equal("full bottles after enchanting", 3, stage.count("experience_bottle"));
			stage.equal("level after enchanting", 29, stage.player.experienceLevel);

			stage.player.getAbilities().instabuild = true;
			stage.player.setExperienceLevels(0);
			stage.useOn(singer);
			stage.equal("full bottles in creative mode", 4, stage.count("experience_bottle"));
			stage.equal("empty bottles in creative mode", 2, stage.count("glass_bottle"));
		}).after(5, stage -> {
		});

		test("chiseled_soulshale.bottle_voice", stage -> {
			// Someone who holds the button down on the last bottle for a moment longer.
			BlockPos singer = stage.at(0, 0, 2);
			stage.set(singer, "chiseled_soulshale");
			stage.player.giveExperiencePoints(24);
			stage.carry("experience_bottle", 1);
			stage.hold("glass_bottle", 1);
			stage.useOn(singer);
			stage.useOn(singer);
			stage.use();
			stage.equal("full bottles, none thrown", 2, stage.count("experience_bottle"));
			stage.equal("points", 12, stage.player.totalExperience);
			stage.check("no hymn", !Compat.hasEffect(stage.player, "regeneration"));
			// Fake players don't tick, and neither do their cooldowns.
			for (int i = 0; i < 20; i++) {
				stage.player.getCooldowns().tick();
			}
			stage.use();
			stage.equal("full bottles after throwing it a second later", 1, stage.count("experience_bottle"));
		});
	}

	private static void echoShard() {
		test("echo_shard.sonar", stage -> {
			stage.hold("echo_shard", 1);
			stage.use();
			stage.equal("message", "Nothing answers within 24 blocks", stage.message());
			// As if that was a while ago, so that the next message doesn't have to wait for this one.
			HiddenTalents.serverStopped();
			stage.summon("cow", 0, 23, 0);
			stage.summon("warden", 0, 5, 0);
			stage.summon("pig", 0, 25, 0);
			ServerPlayer someone = someone(stage, 3, 0, 0);
			together(stage, stage::use, someone);
			for (Mob mob : stage.level.getEntitiesOfClass(Mob.class, new AABB(stage.at(0, 0, 0)).inflate(30))) {
				String type = Compat.id(mob.getType());
				stage.equal(type + " glows", !type.equals("pig"), Compat.hasEffect(mob, "glowing"));
				Compat.removeEffect(mob, "glowing");
			}
			stage.check("players don't", !Compat.hasEffect(someone, "glowing") && !Compat.hasEffect(stage.player, "glowing"));
			stage.equal("left", 1, stage.count("echo_shard"));
			stage.use();
			stage.equal("message while it rests", "Not ready yet: 10 s left", stage.message());
			stage.check("no second ping", stage.mobs().stream().noneMatch(mob -> Compat.hasEffect(mob, "glowing")));
		}).after(201, stage -> {
			stage.use();
			stage.check("glows again after a rest", stage.mobs().stream().anyMatch(mob -> Compat.hasEffect(mob, "glowing")));
		}).after(125, stage -> stage.check("for 6 seconds", stage.mobs().stream().noneMatch(mob -> Compat.hasEffect(mob, "glowing"))));

		test("echo_shard.echo_step", stage -> {
			Vec3 start = stage.player.position();
			stage.sneak(true);
			stage.hold("echo_shard", 5);
			stage.use();
			stage.equal("message without a death", "You haven't died yet", stage.message());
			died(stage, Level.NETHER, stage.at(5, 0, 5));
			stage.use();
			stage.equal("message about another dimension", "You last died in another dimension", stage.message());
			// Nothing but air for 8 blocks around.
			died(stage, Level.OVERWORLD, stage.at(0, -40, 0));
			stage.use();
			stage.equal("message about the void", "There is no safe spot within 8 blocks of where you last died", stage.message());
			stage.equal("left after all that", 5, stage.count("echo_shard"));
			stage.equal("where you still are", start, stage.player.position());

			BlockPos lava = stage.at(5, 0, 5);
			stage.set(lava, "lava");
			// It only looks free here: there is something bad at head height.
			stage.set(stage.at(4, 1, 5), "lava");
			stage.set(stage.at(6, 1, 5), "powder_snow");
			stage.set(stage.at(5, 0, 4), "magma_block");
			died(stage, Level.OVERWORLD, lava);
			stage.use();
			stage.equal("next to the lava, not in it", stage.at(5, 0, 6), stage.player.blockPosition());
			stage.equal("left", 4, stage.count("echo_shard"));
			stage.use();
			stage.equal("left when you are already there", 4, stage.count("echo_shard"));
			stage.equal("message", "This is where you last died", stage.message());
		});

		test("echo_shard.echo_step", stage -> {
			stage.sneak(true);
			stage.hold("echo_shard", 5);
			// Buried in stone: the only way out is on top.
			for (BlockPos pos : BlockPos.betweenClosed(stage.at(-7, 0, -7), stage.at(-1, 4, -1))) {
				stage.set(pos, "stone");
			}
			stage.player.setPos(Vec3.atBottomCenterOf(stage.at(6, 0, 6)));
			died(stage, Level.OVERWORLD, stage.at(-4, 3, -4));
			stage.use();
			stage.equal("on top of the stone", stage.at(-4, 5, -4), stage.player.blockPosition());

			// Deep water without a floor in reach.
			for (int y = 18; y <= 22; y++) {
				stage.set(stage.at(7, y, 7), "water");
			}
			died(stage, Level.OVERWORLD, stage.at(7, 20, 7));
			stage.use();
			stage.equal("afloat", stage.at(7, 22, 7), stage.player.blockPosition());
			for (int y = 18; y <= 22; y++) {
				stage.set(stage.at(7, y, 7), "air");
			}

			// A place that nobody has been to since the server started.
			BlockPos faraway = new BlockPos(2000, -60, -2000);
			died(stage, Level.OVERWORLD, faraway);
			stage.use();
			stage.equal("far away", faraway, stage.player.blockPosition());
			stage.equal("left", 2, stage.count("echo_shard"));
		});

		test("echo_shard.echo_step", stage -> {
			// Buried right below the roof of the Nether. On top of it would be free, but there's no way down from there.
			ServerLevel nether = stage.level.getServer().getLevel(Level.NETHER);
			BlockPos grave = new BlockPos(8, 122, 8);
			for (BlockPos pos : BlockPos.betweenClosed(grave.offset(-8, -8, -8), grave.offset(8, 4, 8))) {
				nether.setBlock(pos, Compat.block("netherrack").defaultBlockState(), 2);
			}
			stage.player = FakePlayers.create(nether, new GameProfile(UUID.randomUUID(), "Understudy"));
			BlockPos start = grave.offset(0, -40, 0);
			stage.player.setPos(Vec3.atBottomCenterOf(start));
			stage.sneak(true);
			stage.hold("echo_shard", 5);
			died(stage, Level.NETHER, grave);
			HiddenTalents.useItem(stage.player, nether, InteractionHand.MAIN_HAND);
			stage.equal("message", "There is no safe spot within 8 blocks of where you last died", stage.message());
			stage.equal("where you still are", start, stage.player.blockPosition());
			// Those who died up there want to get back up there.
			died(stage, Level.NETHER, grave.above(6));
			HiddenTalents.useItem(stage.player, nether, InteractionHand.MAIN_HAND);
			stage.equal("on the roof", grave.above(6), stage.player.blockPosition());
			stage.equal("left", 4, stage.count("echo_shard"));
		});

		test("echo_shard.awaken", stage -> {
			BlockPos shrieker = stage.at(0, 0, 2);
			stage.set(shrieker, "sculk_shrieker");
			died(stage, Level.OVERWORLD, stage.at(7, 0, 7));
			stage.hold("echo_shard", 3);
			stage.useOn(shrieker);
			stage.check("it can summon", stage.state(shrieker).getValue(BlockStateProperties.CAN_SUMMON));
			stage.equal("left", 2, stage.count("echo_shard"));
			stage.sneak(true);
			stage.useOn(shrieker);
			stage.equal("left after using it again", 2, stage.count("echo_shard"));
			stage.equal("message", "This shrieker is already awake", stage.message());
			stage.equal("where you still are", stage.at(0, 0, 0), stage.player.blockPosition());
		});
	}

	private static void discFragment() {
		test("disc_fragment_5.scratch", stage -> {
			stage.hold("disc_fragment_5", 1);
			Mob villager = stage.summon("villager", 6, 0, 6);
			Mob zombie = hunter(stage, villager, "zombie", 0, 11, 0);
			stage.use();
			stage.check("the zombie lost track", zombie.getTarget() == null);
			stage.equal("left", 1, stage.count("disc_fragment_5"));

			HiddenTalents.serverStopped();
			zombie.discard();
			// Neither what is too far away nor what fights the monsters.
			hunter(stage, hunter(stage, villager, "husk", 0, 13, 0), "iron_golem", 4, 0, 6);
			stage.use();
			stage.equal("message", "No monster within 12 blocks is after anyone", stage.message());
			// As if that was a while ago, so that the next message doesn't have to wait for this one.
			HiddenTalents.serverStopped();

			hunter(stage, villager, "skeleton", 2, 0, 2);
			hunter(stage, villager, "zombified_piglin", -4, 0, 2);
			hunter(stage, villager, "wither", 0, 0, 5);
			// A wolf is no monster, unless it's after you. The fake players of some loaders can't be anyone's target.
			stage.summon("wolf", -2, 0, 2).setTarget(stage.player);
			stage.use();
			check(stage, "after scratching", "iron_golem", "husk", "wither");
			stage.use();
			stage.equal("message while it rests", "Not ready yet: 20 s left", stage.message());
		}).after(80, DeepDarkTests::backToTheVillager)
			.after(2, stage -> check(stage, "within 5 seconds", "iron_golem", "husk", "wither"))
			.after(30, stage -> {
				backToTheVillager(stage);
				stage.use();
			})
			.after(2, stage -> check(stage, "after 5 seconds", "iron_golem", "husk", "wither", "skeleton", "zombified_piglin"));

		test("disc_fragment_5.press_copy", stage -> {
			BlockPos jukebox = stage.at(0, 0, 2);
			stage.set(jukebox, "jukebox");
			stage.hold("disc_fragment_5", 5);
			stage.useOn(jukebox);
			stage.equal("left after using it on an empty one", 5, stage.count("disc_fragment_5"));

			// Not an ordinary disc, so that one can tell whether it is a real copy.
			ItemStack disc = Compat.stack("music_disc_cat", 1);
			disc.setDamageValue(1);
			stage.check("the disc is special", !ItemStack.matches(disc, Compat.stack("music_disc_cat", 1)));
			ItemStack original = disc.copy();
			stage.hold(disc);
			stage.useOn(jukebox);
			stage.check("it plays", stage.state(jukebox).getValue(BlockStateProperties.HAS_RECORD));
			stage.hold("disc_fragment_5", 5);
			stage.useOn(jukebox);
			stage.useOn(jukebox);
			stage.equal("message", "Not ready yet: 3 s left", stage.message());
			stage.equal("left", 4, stage.count("disc_fragment_5"));
			stage.check("it still plays", stage.state(jukebox).getValue(BlockStateProperties.HAS_RECORD));
			stage.check("the disc is still in there", ItemStack.matches(original, ((Container) stage.level.getBlockEntity(jukebox)).getItem(0)));
			List<ItemEntity> copies = items(stage);
			stage.equal("copies", 1, copies.size());
			stage.check("just like the original", ItemStack.matches(original, copies.get(0).getItem()));
		}).after(61, stage -> {
			BlockPos jukebox = stage.at(0, 0, 2);
			stage.useOn(jukebox);
			stage.equal("left after another one", 3, stage.count("disc_fragment_5"));
			stage.equal("copies after another one", 2, stage.dropped("music_disc_cat"));
			((Container) stage.level.getBlockEntity(jukebox)).clearContent();
		});

		test("disc_fragment_5.creeper_deal", stage -> {
			stage.hold("disc_fragment_5", 20);
			Mob zombie = stage.summon("zombie", 0, 0, 2);
			stage.useOn(zombie);
			stage.equal("left after offering it to a zombie", 20, stage.count("disc_fragment_5"));
			stage.check("the zombie is still there", zombie.isAlive());
			for (int i = 0; i < 15; i++) {
				Mob creeper = stage.summon("creeper", 0, 0, 2);
				stage.useOn(creeper);
				stage.check("the creeper is gone", creeper.isRemoved());
			}
			stage.equal("left", 5, stage.count("disc_fragment_5"));
			List<ItemEntity> discs = items(stage);
			stage.equal("things dropped", 15, discs.stream().mapToInt(disc -> disc.getItem().getCount()).sum());
			Set<String> kinds = new HashSet<>();
			for (ItemEntity disc : discs) {
				kinds.add(Compat.id(disc.getItem().getItem()));
				stage.check(disc.getItem() + " is a disc that creepers drop", disc.getItem().is(ItemTags.CREEPER_DROP_MUSIC_DISCS));
			}
			stage.check("not always the same one: " + kinds, kinds.size() > 2);

			Mob named = stage.summon("creeper", 0, 0, 2);
			named.setCustomName(Component.literal("Steve"));
			stage.useOn(named);
			stage.check("one with a name stays", named.isAlive());
			stage.equal("left after offering it to one with a name", 5, stage.count("disc_fragment_5"));
			stage.equal("message", "This creeper has a name and doesn't want to leave", stage.message());
		});
	}

	private static void recoveryCompass() {
		test("recovery_compass.last_words", stage -> {
			stage.hold("recovery_compass", 1);
			stage.use();
			stage.equal("message without a death", "You haven't died yet", stage.message());
			died(stage, Level.OVERWORLD, new BlockPos(12, -5, 300));
			stage.use();
			stage.equal("message in the Overworld", "You last died at 12, -5, 300 in the Overworld", stage.message());
			died(stage, Level.NETHER, new BlockPos(-1, 64, 0));
			stage.use();
			stage.equal("message in the Nether", "You last died at -1, 64, 0 in the Nether", stage.message());
			died(stage, Level.END, new BlockPos(1, 2, 3));
			stage.use();
			stage.equal("message in the End", "You last died at 1, 2, 3 in the End", stage.message());
			stage.equal("left", 1, stage.count("recovery_compass"));
		});

		test("recovery_compass.gather", stage -> {
			stage.hold("recovery_compass", 1);
			stage.sneak(true);
			stage.use();
			stage.equal("message", "There is nothing to gather within 16 blocks", stage.message());
			// As if that was a while ago, so that the next message doesn't have to wait for this one.
			HiddenTalents.serverStopped();

			lay(stage, "dirt", 0, 15, 0);
			lay(stage, "sand", 0, 17, 0);
			lay(stage, "clay", 1, 5, 0).setNeverPickUp();
			lay(stage, "gravel", 2, 5, 0).setTarget(UUID.randomUUID());
			lay(stage, "stone", 3, 5, 0).setTarget(stage.player.getUUID());
			lay(stage, "granite", 4, 5, 0).setDefaultPickUpDelay();
			lay(stage, "diorite", 7, 0, 0);
			var orb = new ExperienceOrb(stage.level, stage.player.getX(), stage.player.getY() + 10, stage.player.getZ(), 5);
			stage.level.addFreshEntity(orb);
			Mob cow = stage.summon("cow", 3, 0, 0);
			together(stage, stage::use, someone(stage, 9, 0, 0));
			for (ItemEntity item : items(stage)) {
				String what = Compat.id(item.getItem().getItem());
				boolean wanted = List.of("dirt", "stone", "granite").contains(what);
				stage.equal(what + " came along", wanted, item.position().equals(stage.player.position()));
			}
			stage.equal("things on the ground", 7, items(stage).size());
			stage.check("the experience came along", orb.position().equals(stage.player.position()));
			stage.check("the cow didn't", cow.distanceTo(stage.player) > 2);

			ItemEntity late = lay(stage, "andesite", 0, 0, 6);
			stage.use();
			stage.equal("message while it rests", "Not ready yet: 20 s left", stage.message());
			stage.check("nothing comes while it rests", late.distanceTo(stage.player) > 5);
		}).after(401, stage -> {
			ItemEntity late = lay(stage, "andesite", 0, 0, 5);
			stage.use();
			stage.check("comes after a rest", late.position().equals(stage.player.position()));
		});

		test("recovery_compass.gather", stage -> {
			stage.hold("recovery_compass", 1);
			stage.sneak(true);
			stage.protectEast(3);
			ItemEntity theirs = lay(stage, "diamond", 4, 1, 0);
			var experience = new ExperienceOrb(stage.level, stage.player.getX() + 5, stage.player.getY() + 1, stage.player.getZ(), 5);
			stage.level.addFreshEntity(experience);
			stage.use();
			stage.equal("message", "This land is protected", stage.message());
			stage.check("an item on protected land stays there", theirs.distanceTo(stage.player) > 3);
			stage.check("so does experience", experience.distanceTo(stage.player) > 3);

			// That didn't work out, so it needs no rest.
			ItemEntity free = lay(stage, "dirt", -4, 1, 0);
			stage.use();
			stage.check("an item outside comes along", free.position().equals(stage.player.position()));
			stage.check("the one on protected land still doesn't", theirs.distanceTo(stage.player) > 3);
			stage.check("nor does the experience", experience.distanceTo(stage.player) > 3);
		});

		test("recovery_compass.second_chance", stage -> {
			stage.offhand("recovery_compass");
			stage.passive();
			stage.check("nothing without a death", !Compat.hasEffect(stage.player, "speed"));
			died(stage, Level.OVERWORLD, stage.at(0, 33, 0));
			stage.passive();
			stage.check("nothing 33 blocks away", !Compat.hasEffect(stage.player, "speed"));
			died(stage, Level.NETHER, stage.at(0, 0, 0));
			stage.passive();
			stage.check("nothing in the wrong dimension", !Compat.hasEffect(stage.player, "speed"));
			died(stage, Level.OVERWORLD, stage.at(0, 32, 0));
			stage.offhand("compass");
			stage.hold("recovery_compass", 1);
			stage.passive();
			stage.check("nothing in the main hand", !Compat.hasEffect(stage.player, "speed"));
			stage.offhand("recovery_compass");
			stage.passive();
			stage.check("Speed II", stage.has(stage.player, "speed", 2));
			stage.check("Resistance I", stage.has(stage.player, "resistance", 1));
		});
	}

	// ---- other people, and things lying around

	private static ServerPlayer someone(Stage stage, int x, int y, int z) {
		ServerPlayer someone = FakePlayers.create(stage.level, new GameProfile(UUID.randomUUID(), "Someone"));
		someone.setPos(Vec3.atBottomCenterOf(stage.at(x, y, z)));
		return someone;
	}

	/** Lets others be there while something happens. The world only knows of players who have joined. */
	private static void together(Stage stage, Runnable what, ServerPlayer... others) {
		stage.level.players().addAll(List.of(others));
		try {
			what.run();
		} finally {
			stage.level.players().removeAll(List.of(others));
		}
	}

	private static void died(Stage stage, ResourceKey<Level> dimension, BlockPos pos) {
		stage.player.setLastDeathLocation(Optional.of(GlobalPos.of(dimension, pos)));
	}

	private static ItemEntity lay(Stage stage, String item, int x, int y, int z) {
		Vec3 at = stage.middle(x, y, z);
		var entity = new ItemEntity(stage.level, at.x, at.y, at.z, Compat.stack(item, 1));
		stage.level.addFreshEntity(entity);
		return entity;
	}

	private static List<ItemEntity> items(Stage stage) {
		return stage.level.getEntitiesOfClass(ItemEntity.class, new AABB(stage.at(0, 0, 0)).inflate(24));
	}

	/** A mob that has its eye on another one. */
	private static Mob hunter(Stage stage, Mob prey, String type, int x, int y, int z) {
		Mob mob = stage.summon(type, x, y, z);
		mob.setTarget(prey);
		stage.check(type + " is after something", mob.getTarget() == prey);
		return mob;
	}

	/** All but the wolf go for the villager again. */
	private static void backToTheVillager(Stage stage) {
		Mob villager = stage.mobs().stream().filter(mob -> Compat.id(mob.getType()).equals("villager")).findFirst().orElseThrow();
		stage.mobs().stream().filter(mob -> mob != villager && !Compat.id(mob.getType()).equals("wolf")).forEach(mob -> mob.setTarget(villager));
	}

	/** Checks that these mobs have a target, and that no others do. */
	private static void check(Stage stage, String when, String... hunting) {
		for (Mob mob : stage.mobs()) {
			String type = Compat.id(mob.getType());
			stage.equal(type + " has a target " + when, List.of(hunting).contains(type), mob.getTarget() != null);
		}
	}
}

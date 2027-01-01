package io.github.isensehostility.hiddentalents;

import java.nio.file.Path;
import java.util.function.Consumer;

import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Everything a mod loader has to call. The use methods run on both sides and return true if the click was ours, in which
 * case the loader stops Minecraft from doing anything else with it. Only the main hand counts, so that an item can be kept
 * in the off hand without going off at every click.
 */
public final class HiddenTalents {
	public static final String MOD_ID = "hiddentalents";

	/** Jars built with -Pselftest can try out every talent by themselves. In others there is nothing to find. */
	private static final Consumer<MinecraftServer> SELF_TEST = findSelfTest();

	private static Protection protection;

	private HiddenTalents() {
	}

	private static Consumer<MinecraftServer> findSelfTest() {
		if (!Boolean.getBoolean(MOD_ID + ".selftest")) {
			return null;
		}
		try {
			var tick = Class.forName(HiddenTalents.class.getPackageName() + ".SelfTest").getMethod("tick", MinecraftServer.class);
			return server -> {
				try {
					tick.invoke(null, server);
				} catch (ReflectiveOperationException error) {
					throw new IllegalStateException(error);
				}
			};
		} catch (ReflectiveOperationException error) {
			return null;
		}
	}

	public static void init(Path configFolder, Protection landProtection) {
		protection = landProtection;
		Talents.registerAll();
		Config.load(configFolder);
	}

	static Protection protection() {
		return protection;
	}

	/** A right-click that hit nothing, or nothing that wanted it. */
	public static boolean useItem(Player player, Level level, InteractionHand hand) {
		if (hand != InteractionHand.MAIN_HAND || player.isSpectator()) {
			return false;
		}
		ItemStack stack = player.getItemInHand(hand);
		return Talents.perform(new Act(player, level, hand, stack, null, null), Compat.id(stack.getItem()), Talent.Trigger.AIR);
	}

	public static boolean useOnBlock(Player player, Level level, InteractionHand hand, BlockHitResult hit) {
		BlockPos pos = hit.getBlockPos();
		if (hand != InteractionHand.MAIN_HAND || player.isSpectator() || !level.mayInteract(player, pos) || !player.mayBuild()) {
			return false;
		}
		ItemStack stack = player.getItemInHand(hand);
		Act act = new Act(player, level, hand, stack, hit, null);
		// What the item can do to a block goes first, then what the block can do with an item.
		return Talents.perform(act, Compat.id(stack.getItem()), Talent.Trigger.BLOCK)
			|| Talents.perform(act, Compat.id(act.state().getBlock()), Talent.Trigger.ON_BLOCK);
	}

	public static boolean useOnEntity(Player player, Level level, InteractionHand hand, Entity entity) {
		if (hand != InteractionHand.MAIN_HAND || player.isSpectator() || entity instanceof Player || !entity.isAlive()) {
			return false;
		}
		ItemStack stack = player.getItemInHand(hand);
		Act act = new Act(player, level, hand, stack, null, entity);
		return Talents.perform(act, Compat.id(stack.getItem()), Talent.Trigger.ENTITY)
			|| Talents.perform(act, Compat.id(entity.getType()), Talent.Trigger.ON_ENTITY);
	}

	/** Once per game tick, on the server. */
	public static void serverTick(MinecraftServer server) {
		Timeline.tick();
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			playerTick(player);
		}
		if (SELF_TEST != null) {
			SELF_TEST.accept(server);
		}
	}

	static void playerTick(ServerPlayer player) {
		if (player.isSpectator() || !player.isAlive()) {
			return;
		}
		ItemStack offhand = player.getOffhandItem();
		for (Talent talent : Talents.PASSIVE) {
			// Spread out over the ticks, so that not everything happens in the same one.
			if ((player.tickCount + player.getId()) % talent.interval() != 0 || !Config.isOn(talent)) {
				continue;
			}
			ItemStack stack = switch (talent.trigger()) {
				case OFFHAND -> offhand;
				case LOOK -> player.getUseItem();
				default -> Act.find(player, talent.owner());
			};
			boolean held = !stack.isEmpty() && Compat.id(stack.getItem()).equals(talent.owner());
			Act act = new Act(player, player.level(), InteractionHand.OFF_HAND, stack, null, null);
			if (held && talent.fits(act)) {
				talent.perform(act);
			} else if (talent.otherwise() != null) {
				talent.otherwise().accept(act);
			}
		}
	}

	/** Everything here is about players who are online, so none of it may outlive the server. */
	public static void serverStopped() {
		Timeline.clear();
		Rest.clear();
		Act.clear();
		MagicTalents.clear();
	}
}

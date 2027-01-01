package io.github.isensehostility.hiddentalents;

import java.util.List;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;

public final class FabricEntry implements ModInitializer {
	@Override
	public void onInitialize() {
		HiddenTalents.init(FabricLoader.getInstance().getConfigDir(), new Events());
		// After everyone else, so that mods that protect land have their say first.
		var late = ResourceLocation.fromNamespaceAndPath(HiddenTalents.MOD_ID, "late");
		for (Event<?> event : List.of(UseItemCallback.EVENT, UseBlockCallback.EVENT, UseEntityCallback.EVENT)) {
			event.addPhaseOrdering(Event.DEFAULT_PHASE, late);
		}
		UseItemCallback.EVENT.register(late, (player, level, hand) -> HiddenTalents.useItem(player, level, hand)
			? InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide) : InteractionResultHolder.pass(player.getItemInHand(hand)));
		UseBlockCallback.EVENT.register(late, (player, level, hand, hit) -> HiddenTalents.useOnBlock(player, level, hand, hit)
			? InteractionResult.sidedSuccess(level.isClientSide) : InteractionResult.PASS);
		UseEntityCallback.EVENT.register(late, FabricEntry::useOnEntity);
		ServerTickEvents.END_SERVER_TICK.register(HiddenTalents::serverTick);
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> HiddenTalents.serverStopped());
	}

	/**
	 * A click on an entity is two packets here, one with the exact spot and one without, and Fabric asks the server at both.
	 * The second one is the real one: Minecraft trades, feeds and mounts there.
	 */
	private static InteractionResult useOnEntity(Player player, Level level, InteractionHand hand, Entity entity, EntityHitResult hit) {
		if (!level.isClientSide && hit != null || !HiddenTalents.useOnEntity(player, level, hand, entity)) {
			return InteractionResult.PASS;
		}
		if (level.isClientSide) {
			// Once a click is ours, Fabric sends only the first. The server may think otherwise, if the talent is switched off there.
			ClientCompat.sendInteract(player, hand, entity);
		}
		return InteractionResult.SUCCESS;
	}

	/** Fabric has no event for a block that a player changes some other way, so this asks about breaking it. */
	private static final class Events implements Protection {
		@Override
		public boolean mayChange(ServerPlayer player, ServerLevel level, BlockPos pos) {
			return PlayerBlockBreakEvents.BEFORE.invoker().beforeBlockBreak(level, player, pos, level.getBlockState(pos), level.getBlockEntity(pos));
		}

		@Override
		public boolean mayAttack(ServerPlayer player, Entity entity) {
			return AttackEntityCallback.EVENT.invoker().interact(player, player.level(), InteractionHand.MAIN_HAND, entity, null) == InteractionResult.PASS;
		}
	}
}

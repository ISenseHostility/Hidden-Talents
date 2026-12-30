package io.github.isensehostility.hiddentalents;

import java.util.List;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.resources.Identifier;
import net.minecraft.world.InteractionResult;

public final class FabricEntry implements ModInitializer {
	@Override
	public void onInitialize() {
		HiddenTalents.init(FabricLoader.getInstance().getConfigDir());
		// After everyone else, so that mods that protect land have their say first.
		var late = Identifier.fromNamespaceAndPath(HiddenTalents.MOD_ID, "late");
		for (Event<?> event : List.of(UseItemCallback.EVENT, UseBlockCallback.EVENT, UseEntityCallback.EVENT)) {
			event.addPhaseOrdering(Event.DEFAULT_PHASE, late);
		}
		UseItemCallback.EVENT.register(late, (player, level, hand) -> HiddenTalents.useItem(player, level, hand)
			? InteractionResult.SUCCESS : InteractionResult.PASS);
		UseBlockCallback.EVENT.register(late, (player, level, hand, hit) -> HiddenTalents.useOnBlock(player, level, hand, hit) ? InteractionResult.SUCCESS : InteractionResult.PASS);
		UseEntityCallback.EVENT.register(late, (player, level, hand, entity, hit) -> HiddenTalents.useOnEntity(player, level, hand, entity) ? InteractionResult.SUCCESS : InteractionResult.PASS);
		ServerTickEvents.END_SERVER_TICK.register(HiddenTalents::serverTick);
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> HiddenTalents.serverStopped());
	}
}

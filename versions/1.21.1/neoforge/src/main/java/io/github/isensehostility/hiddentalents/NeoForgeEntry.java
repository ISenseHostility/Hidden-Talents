package io.github.isensehostility.hiddentalents;

import net.minecraft.world.InteractionResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

@Mod(HiddenTalents.MOD_ID)
public final class NeoForgeEntry {
	public NeoForgeEntry() {
		HiddenTalents.init(FMLPaths.CONFIGDIR.get());
		// After everyone else, so that mods that protect land have their say first.
		NeoForge.EVENT_BUS.addListener(EventPriority.LOW, NeoForgeEntry::useItem);
		NeoForge.EVENT_BUS.addListener(EventPriority.LOW, NeoForgeEntry::useOnBlock);
		NeoForge.EVENT_BUS.addListener(EventPriority.LOW, NeoForgeEntry::useOnEntity);
		NeoForge.EVENT_BUS.addListener(NeoForgeEntry::tick);
		NeoForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> HiddenTalents.serverStopped());
		if (FMLEnvironment.dist == Dist.CLIENT) {
			NeoForge.EVENT_BUS.addListener((ItemTooltipEvent event) -> Tooltips.add(event.getItemStack(), event.getToolTip()));
		}
	}

	private static void useItem(PlayerInteractEvent.RightClickItem event) {
		if (HiddenTalents.useItem(event.getEntity(), event.getLevel(), event.getHand())) {
			event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
			event.setCanceled(true);
		}
	}

	/** Some mods that protect land refuse one half of a click instead of cancelling it. */
	private static boolean isRefused(PlayerInteractEvent.RightClickBlock event) {
		return event.getUseBlock() == TriState.FALSE || event.getUseItem() == TriState.FALSE;
	}

	private static void useOnBlock(PlayerInteractEvent.RightClickBlock event) {
		if (!isRefused(event) && HiddenTalents.useOnBlock(event.getEntity(), event.getLevel(), event.getHand(), event.getHitVec())) {
			event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
			event.setCanceled(true);
		}
	}

	private static void useOnEntity(PlayerInteractEvent.EntityInteract event) {
		if (HiddenTalents.useOnEntity(event.getEntity(), event.getLevel(), event.getHand(), event.getTarget())) {
			event.setCancellationResult(InteractionResult.sidedSuccess(event.getLevel().isClientSide));
			event.setCanceled(true);
		}
	}

	private static void tick(ServerTickEvent.Post event) {
		HiddenTalents.serverTick(event.getServer());
	}
}

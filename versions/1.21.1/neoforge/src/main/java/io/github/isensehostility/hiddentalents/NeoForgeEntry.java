package io.github.isensehostility.hiddentalents;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.BlockSnapshot;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

@Mod(HiddenTalents.MOD_ID)
public final class NeoForgeEntry {
	public NeoForgeEntry() {
		HiddenTalents.init(FMLPaths.CONFIGDIR.get(), new Events());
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

	private static final class Events implements Protection {
		@Override
		public boolean mayChange(ServerPlayer player, ServerLevel level, BlockPos pos) {
			BlockSnapshot block = BlockSnapshot.create(level.dimension(), level, pos);
			return !NeoForge.EVENT_BUS.post(new Placing(block, level.getBlockState(pos), player)).isCanceled();
		}

		@Override
		public boolean mayAttack(ServerPlayer player, Entity entity) {
			return !NeoForge.EVENT_BUS.post(new AttackEntityEvent(player, entity)).isCanceled();
		}
	}

	/** Mods that protect land see no harm in placing air. Where there is nothing yet, this says that something comes there. */
	private static final class Placing extends BlockEvent.EntityPlaceEvent {
		private Placing(BlockSnapshot block, BlockState against, ServerPlayer player) {
			super(block, against, player);
		}

		@Override
		public BlockState getPlacedBlock() {
			BlockState now = super.getPlacedBlock();
			return now.isAir() ? Blocks.STRUCTURE_VOID.defaultBlockState() : now;
		}
	}
}

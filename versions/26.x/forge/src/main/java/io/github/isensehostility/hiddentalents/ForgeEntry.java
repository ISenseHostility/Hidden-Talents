package io.github.isensehostility.hiddentalents;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.util.BlockSnapshot;
import net.minecraftforge.common.util.Result;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.listener.Priority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.fml.loading.FMLPaths;

@Mod(HiddenTalents.MOD_ID)
public final class ForgeEntry {
	public ForgeEntry() {
		HiddenTalents.init(FMLPaths.CONFIGDIR.get(), new Events());
		// After everyone else, so that mods that protect land have their say first.
		PlayerInteractEvent.RightClickItem.BUS.addListener(Priority.LOW, ForgeEntry::useItem);
		PlayerInteractEvent.RightClickBlock.BUS.addListener(Priority.LOW, ForgeEntry::useOnBlock);
		PlayerInteractEvent.EntityInteractSpecific.BUS.addListener(Priority.LOW, ForgeEntry::useOnEntity);
		TickEvent.ServerTickEvent.Post.BUS.addListener(event -> HiddenTalents.serverTick(event.server()));
		ServerStoppedEvent.BUS.addListener(event -> HiddenTalents.serverStopped());
		if (FMLEnvironment.dist == Dist.CLIENT) {
			ItemTooltipEvent.BUS.addListener(event -> Tooltips.add(event.getItemStack(), event.getToolTip()));
		}
	}

	// On this Forge, returning true cancels the event.

	private static boolean useItem(PlayerInteractEvent.RightClickItem event) {
		if (!HiddenTalents.useItem(event.getEntity(), event.getLevel(), event.getHand())) {
			return false;
		}
		event.setCancellationResult(InteractionResult.SUCCESS);
		return true;
	}

	/** Some mods that protect land refuse one half of a click instead of cancelling it. */
	private static boolean isRefused(PlayerInteractEvent.RightClickBlock event) {
		return event.getUseBlock() == Result.DENY || event.getUseItem() == Result.DENY;
	}

	private static boolean useOnBlock(PlayerInteractEvent.RightClickBlock event) {
		if (isRefused(event) || !HiddenTalents.useOnBlock(event.getEntity(), event.getLevel(), event.getHand(), event.getHitVec())) {
			return false;
		}
		event.setCancellationResult(InteractionResult.SUCCESS);
		return true;
	}

	private static boolean useOnEntity(PlayerInteractEvent.EntityInteractSpecific event) {
		if (!HiddenTalents.useOnEntity(event.getEntity(), event.getLevel(), event.getHand(), event.getTarget())) {
			return false;
		}
		event.setCancellationResult(InteractionResult.SUCCESS);
		return true;
	}

	private static final class Events implements Protection {
		@Override
		public boolean mayChange(ServerPlayer player, ServerLevel level, BlockPos pos) {
			BlockState state = level.getBlockState(pos);
			if (state.isAir()) {
				// Mods that protect land see no harm in placing air.
				return !BlockEvent.BreakEvent.BUS.post(new BlockEvent.BreakEvent(level, pos, state, player, Result.DEFAULT));
			}
			BlockSnapshot block = BlockSnapshot.create(level.dimension(), level, pos);
			return !BlockEvent.EntityPlaceEvent.BUS.post(new BlockEvent.EntityPlaceEvent(block, state, player));
		}

		@Override
		public boolean mayAttack(ServerPlayer player, Entity entity) {
			return !AttackEntityEvent.BUS.post(new AttackEntityEvent(player, entity));
		}
	}
}

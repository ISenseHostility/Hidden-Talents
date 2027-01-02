package io.github.isensehostility.hiddentalents;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.BlockSnapshot;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.fml.loading.FMLPaths;

@Mod(HiddenTalents.MOD_ID)
public final class ForgeEntry {
	public ForgeEntry() {
		HiddenTalents.init(FMLPaths.CONFIGDIR.get(), new Events());
		// After everyone else, so that mods that protect land have their say first.
		MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, ForgeEntry::useItem);
		MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, ForgeEntry::useOnBlock);
		MinecraftForge.EVENT_BUS.addListener(EventPriority.LOW, ForgeEntry::useOnEntity);
		MinecraftForge.EVENT_BUS.addListener(ForgeEntry::tick);
		MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> HiddenTalents.serverStopped());
		if (FMLEnvironment.dist == Dist.CLIENT) {
			MinecraftForge.EVENT_BUS.addListener((ItemTooltipEvent event) -> Tooltips.add(event.getItemStack(), event.getToolTip()));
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
		return event.getUseBlock() == Event.Result.DENY || event.getUseItem() == Event.Result.DENY;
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

	private static void tick(TickEvent.ServerTickEvent event) {
		if (event.phase == TickEvent.Phase.END) {
			HiddenTalents.serverTick(event.getServer());
		}
	}

	private static final class Events implements Protection {
		@Override
		public boolean mayChange(ServerPlayer player, ServerLevel level, BlockPos pos) {
			BlockState state = level.getBlockState(pos);
			if (state.isAir()) {
				// Mods that protect land see no harm in placing air.
				return !MinecraftForge.EVENT_BUS.post(new BlockEvent.BreakEvent(level, pos, state, player));
			}
			BlockSnapshot block = BlockSnapshot.create(level.dimension(), level, pos);
			return !MinecraftForge.EVENT_BUS.post(new BlockEvent.EntityPlaceEvent(block, state, player));
		}

		@Override
		public boolean mayAttack(ServerPlayer player, Entity entity) {
			return !MinecraftForge.EVENT_BUS.post(new AttackEntityEvent(player, entity));
		}
	}
}

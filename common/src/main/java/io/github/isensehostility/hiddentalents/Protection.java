package io.github.isensehostility.hiddentalents;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

/**
 * Asks the mods that protect land. They see every click for themselves, and ours only count if they let them through. But they
 * can't know what else a talent reaches from there, so each loader asks them here, with the event for doing it by hand.
 */
public interface Protection {
	boolean mayChange(ServerPlayer player, ServerLevel level, BlockPos pos);

	boolean mayAttack(ServerPlayer player, Entity entity);
}

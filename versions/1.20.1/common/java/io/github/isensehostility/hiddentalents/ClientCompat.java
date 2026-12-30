package io.github.isensehostility.hiddentalents;

import net.minecraft.network.protocol.game.ServerboundInteractPacket;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

/** The same as {@link Compat}, for what only a client has. A server must never load this class. */
final class ClientCompat {
	private ClientCompat() {
	}

	static boolean isShiftDown() {
		return net.minecraft.client.gui.screens.Screen.hasShiftDown();
	}

	static void sendInteract(Player player, InteractionHand hand, Entity entity) {
		net.minecraft.client.Minecraft.getInstance().getConnection().send(ServerboundInteractPacket.createInteractionPacket(entity, player.isShiftKeyDown(), hand));
	}
}

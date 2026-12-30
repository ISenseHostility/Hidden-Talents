package io.github.isensehostility.hiddentalents;

import com.mojang.authlib.GameProfile;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;

/** Players that aren't there. This Forge has none of its own, so it's a player at the end of a line that nobody picked up. */
final class FakePlayers {
	private FakePlayers() {
	}

	static ServerPlayer create(ServerLevel level, GameProfile profile) {
		var server = level.getServer();
		ServerPlayer player = new ServerPlayer(server, level, profile, ClientInformation.createDefault());
		player.connection = new ServerGamePacketListenerImpl(server, new Connection(PacketFlow.SERVERBOUND), player, CommonListenerCookie.createInitial(profile, false));
		return player;
	}

	/** Right-clicks an entity, by way of the loader's event. */
	static void interact(ServerPlayer player, Entity entity, InteractionHand hand) {
		player.interactOn(entity, hand, entity.position());
	}
}

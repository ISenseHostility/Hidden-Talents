package io.github.isensehostility.hiddentalents;

import java.util.function.Predicate;

import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

/** Players that aren't there. The loader's own ones ignore teleports, and mobs ignore them, so it's an ordinary player whose connection keeps quiet. */
final class FakePlayers {
	private FakePlayers() {
	}

	static ServerPlayer create(ServerLevel level, GameProfile profile) {
		var server = level.getServer();
		ServerPlayer player = new ServerPlayer(server, level, profile, ClientInformation.createDefault());
		player.connection = new ServerGamePacketListenerImpl(server, new Connection(PacketFlow.SERVERBOUND), player, CommonListenerCookie.createInitial(profile, false)) {
			@Override
			public void send(Packet<?> packet) {
			}
		};
		return player;
	}

	/** Right-clicks an entity, by way of the loader's event. */
	static void interact(ServerPlayer player, Entity entity, InteractionHand hand) {
		player.interactOn(entity, hand, entity.position());
	}

	/** Stands in for a mod that protects land: refuses whatever happens there, by way of the loader's events. Like the real ones, it doesn't mind placing air. */
	static void protect(Predicate<BlockPos> land) {
		NeoForge.EVENT_BUS.addListener((BlockEvent.EntityPlaceEvent event) -> event.setCanceled(!event.getPlacedBlock().isAir() && land.test(event.getPos())));
		NeoForge.EVENT_BUS.addListener((AttackEntityEvent event) -> event.setCanceled(land.test(event.getTarget().blockPosition())));
	}
}

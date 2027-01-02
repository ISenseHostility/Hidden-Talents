package io.github.isensehostility.hiddentalents;

import java.util.function.Predicate;

import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.level.BlockEvent;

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

	/** Stands in for a mod that protects land: refuses whatever happens there, by way of the loader's events. Like the real ones, it doesn't mind placing air. */
	static void protect(Predicate<BlockPos> land) {
		// On this Forge, returning true cancels the event.
		BlockEvent.EntityPlaceEvent.BUS.addListener((Predicate<BlockEvent.EntityPlaceEvent>) event -> !event.getPlacedBlock().isAir() && land.test(event.getPos()));
		BlockEvent.BreakEvent.BUS.addListener((Predicate<BlockEvent.BreakEvent>) event -> land.test(event.getPos()));
		AttackEntityEvent.BUS.addListener((Predicate<AttackEntityEvent>) event -> land.test(event.getTarget().blockPosition()));
	}
}

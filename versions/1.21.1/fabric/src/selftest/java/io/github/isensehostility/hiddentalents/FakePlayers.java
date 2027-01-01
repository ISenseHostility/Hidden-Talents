package io.github.isensehostility.hiddentalents;

import java.util.function.Predicate;

import com.mojang.authlib.GameProfile;
import net.fabricmc.fabric.api.entity.FakePlayer;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.EntityHitResult;

/** Players that aren't there. Every loader has its own. */
final class FakePlayers {
	private FakePlayers() {
	}

	static ServerPlayer create(ServerLevel level, GameProfile profile) {
		return FakePlayer.get(level, profile);
	}

	/** Right-clicks an entity, by way of the loader's event. A click is two packets here, and the event comes with both. */
	static void interact(ServerPlayer player, Entity entity, InteractionHand hand) {
		UseEntityCallback.EVENT.invoker().interact(player, player.level(), hand, entity, new EntityHitResult(entity));
		if (UseEntityCallback.EVENT.invoker().interact(player, player.level(), hand, entity, null) == InteractionResult.PASS) {
			player.interactOn(entity, hand);
		}
	}

	/** Stands in for a mod that protects land: refuses whatever happens there, by way of the loader's events. */
	static void protect(Predicate<BlockPos> land) {
		PlayerBlockBreakEvents.BEFORE.register((level, player, pos, state, blockEntity) -> !land.test(pos));
		AttackEntityCallback.EVENT.register((player, level, hand, entity, hit) -> land.test(entity.blockPosition()) ? InteractionResult.FAIL : InteractionResult.PASS);
	}
}

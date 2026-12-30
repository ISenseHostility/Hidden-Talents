package io.github.isensehostility.hiddentalents;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.clock.WorldClocks;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gamerules.GameRules;

/** The things that only {@link FieldTalents} needs, for this Minecraft version. */
final class FieldCompat {
	private FieldCompat() {
	}

	/** How fast the sun moves. 1 is normal, 0 means that it's been told to stand still. */
	static float clockSpeed(ServerLevel level) {
		if (!level.getGameRules().get(GameRules.ADVANCE_TIME)) {
			return 0;
		}
		var clocks = level.getServer().clockManager().packState().clocks();
		return level.registryAccess().get(WorldClocks.OVERWORLD).map(clocks::get).map(clock -> clock.paused() ? 0 : clock.rate()).orElse(1F);
	}

	/** Whether the weather may change by itself. */
	static boolean isWeatherChanging(ServerLevel level) {
		return level.getGameRules().get(GameRules.ADVANCE_WEATHER);
	}

	static boolean hasHarmful(LivingEntity who) {
		return who.getActiveEffects().stream().anyMatch(active -> active.getEffect().value().getCategory() == MobEffectCategory.HARMFUL);
	}

	/** Whether a player could get on and ride away. */
	static boolean isMount(Mob mob) {
		// Happy ghasts have a harness instead of a saddle.
		return mob.isSaddled() || mob.isWearingBodyArmor() && Compat.id(mob.getType()).equals("happy_ghast");
	}

	/** Keeps Minecraft from doing anything with this item for a moment, such as placing it. */
	static void pause(Player player, ItemStack stack, int ticks) {
		player.getCooldowns().addCooldown(stack, ticks);
	}
}

package io.github.isensehostility.hiddentalents;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Saddleable;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;

/** The things that only {@link FieldTalents} needs, for this Minecraft version. */
final class FieldCompat {
	private FieldCompat() {
	}

	/** How fast the sun moves. 1 is normal, 0 means that it's been told to stand still. */
	static float clockSpeed(ServerLevel level) {
		return level.getGameRules().getBoolean(GameRules.RULE_DAYLIGHT) ? 1 : 0;
	}

	/** Whether the weather may change by itself. */
	static boolean isWeatherChanging(ServerLevel level) {
		return level.getGameRules().getBoolean(GameRules.RULE_WEATHER_CYCLE);
	}

	static boolean hasHarmful(LivingEntity who) {
		return who.getActiveEffects().stream().anyMatch(active -> active.getEffect().value().getCategory() == MobEffectCategory.HARMFUL);
	}

	/** Whether a player could get on and ride away. */
	static boolean isMount(Mob mob) {
		return mob instanceof Saddleable mount && mount.isSaddled();
	}

	/** Keeps Minecraft from doing anything with this item for a moment, such as placing it. */
	static void pause(Player player, ItemStack stack, int ticks) {
		player.getCooldowns().addCooldown(stack.getItem(), ticks);
	}
}

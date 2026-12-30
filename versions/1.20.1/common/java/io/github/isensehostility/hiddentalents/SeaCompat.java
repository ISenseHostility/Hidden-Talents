package io.github.isensehostility.hiddentalents;

import java.util.UUID;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.GameRules;

/** What only the talents from the sea need, for this Minecraft version. */
final class SeaCompat {
	private static final UUID NEARSIGHTED = UUID.fromString("5f0a7f5e-2f3a-4c7e-9d55-6b1c0f6e1a42");

	private SeaCompat() {
	}

	/** Whether the game rule lets the weather change by itself. */
	static boolean weatherChanges(ServerLevel level) {
		return level.getGameRules().getBoolean(GameRules.RULE_WEATHER_CYCLE);
	}

	/** Makes a mob see almost nothing, or as far as it could before. Not saved with the mob. */
	static void setNearsighted(Mob mob, boolean nearsighted) {
		AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
		if (range == null || nearsighted == (range.getModifier(NEARSIGHTED) != null)) {
			return;
		}
		if (nearsighted) {
			// A range of 0 would mean that there is no limit.
			range.addTransientModifier(new AttributeModifier(NEARSIGHTED, HiddenTalents.MOD_ID + ":ink_cloud", -0.99, AttributeModifier.Operation.MULTIPLY_TOTAL));
		} else {
			range.removeModifier(NEARSIGHTED);
		}
	}
}

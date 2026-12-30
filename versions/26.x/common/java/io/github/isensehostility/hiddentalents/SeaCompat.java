package io.github.isensehostility.hiddentalents;

import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.gamerules.GameRules;

/** What only the talents from the sea need, for this Minecraft version. */
final class SeaCompat {
	private static final Identifier NEARSIGHTED = Identifier.parse(HiddenTalents.MOD_ID + ":ink_cloud");

	private SeaCompat() {
	}

	/** Whether the game rule lets the weather change by itself. */
	static boolean weatherChanges(ServerLevel level) {
		return level.getGameRules().get(GameRules.ADVANCE_WEATHER);
	}

	/** Makes a mob see almost nothing, or as far as it could before. Not saved with the mob. */
	static void setNearsighted(Mob mob, boolean nearsighted) {
		AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
		if (range == null || nearsighted == range.hasModifier(NEARSIGHTED)) {
			return;
		}
		if (nearsighted) {
			// A range of 0 would mean that there is no limit.
			range.addTransientModifier(new AttributeModifier(NEARSIGHTED, -0.99, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
		} else {
			range.removeModifier(NEARSIGHTED);
		}
	}
}

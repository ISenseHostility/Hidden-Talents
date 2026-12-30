package io.github.isensehostility.hiddentalents;

import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipePropertySet;
import net.minecraft.world.level.Level;

/** What furnace minecarts, brushes and heavy cores need from this Minecraft version. */
final class WorkshopCompat {
	private static final Identifier ANCHOR = Identifier.parse(HiddenTalents.MOD_ID + ":heavy_core_blast_anchor");

	private WorkshopCompat() {
	}

	/** Whether a furnace could do anything with it. A client only knows that much, not what comes out. */
	static boolean canSmelt(Level level, ItemStack stack) {
		return level.recipeAccess().propertySet(RecipePropertySet.FURNACE_INPUT).test(stack);
	}

	/** Explosions have a knockback of their own, which {@link Compat#setAnchored} does nothing about. */
	static void setBlastAnchored(Player player, boolean anchored) {
		AttributeInstance resistance = player.getAttribute(Attributes.EXPLOSION_KNOCKBACK_RESISTANCE);
		if (resistance == null || anchored == resistance.hasModifier(ANCHOR)) {
			return;
		}
		if (anchored) {
			resistance.addTransientModifier(new AttributeModifier(ANCHOR, 1.0, AttributeModifier.Operation.ADD_VALUE));
		} else {
			resistance.removeModifier(ANCHOR);
		}
	}
}

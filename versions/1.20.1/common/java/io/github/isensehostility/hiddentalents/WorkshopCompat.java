package io.github.isensehostility.hiddentalents;

import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;

/** What furnace minecarts, brushes and heavy cores need from this Minecraft version. */
final class WorkshopCompat {
	private WorkshopCompat() {
	}

	/** Whether a furnace could do anything with it. */
	static boolean canSmelt(Level level, ItemStack stack) {
		return level.getRecipeManager().getRecipeFor(RecipeType.SMELTING, new SimpleContainer(stack), level).isPresent();
	}

	/** Explosions have a knockback of their own, which {@link Compat#setAnchored} does nothing about. */
	static void setBlastAnchored(Player player, boolean anchored) {
		// There is no heavy core in this version.
	}
}

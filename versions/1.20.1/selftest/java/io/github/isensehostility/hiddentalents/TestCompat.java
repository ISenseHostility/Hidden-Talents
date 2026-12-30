package io.github.isensehostility.hiddentalents;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.TransientCraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;

/** What only the tests need, for this Minecraft version. */
final class TestCompat {
	private TestCompat() {
	}

	@SuppressWarnings("removal")
	static Entity create(ServerLevel level, String type) {
		return BuiltInRegistries.ENTITY_TYPE.get(new ResourceLocation(type)).create(level);
	}

	/** What a crafting table makes of these ingredients, or an empty stack. */
	static ItemStack craft(ServerLevel level, String... grid) {
		var menu = new AbstractContainerMenu(null, 0) {
			@Override
			public ItemStack quickMoveStack(Player player, int slot) {
				return ItemStack.EMPTY;
			}

			@Override
			public boolean stillValid(Player player) {
				return true;
			}
		};
		var input = new TransientCraftingContainer(menu, 3, 3);
		for (int i = 0; i < 9; i++) {
			input.setItem(i, slot(grid, i));
		}
		return level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, input, level)
			.map(recipe -> recipe.assemble(input, level.registryAccess()))
			.orElse(ItemStack.EMPTY);
	}

	private static ItemStack slot(String[] grid, int slot) {
		return slot >= grid.length || grid[slot].isEmpty() ? ItemStack.EMPTY : Compat.stack(grid[slot], 1);
	}
}

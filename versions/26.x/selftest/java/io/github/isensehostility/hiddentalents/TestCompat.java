package io.github.isensehostility.hiddentalents;

import java.util.stream.IntStream;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;

/** What only the tests need, for this Minecraft version. */
final class TestCompat {
	private TestCompat() {
	}

	static Entity create(ServerLevel level, String type) {
		return BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(type)).create(level, EntitySpawnReason.COMMAND);
	}

	/** What a crafting table makes of these ingredients, or an empty stack. */
	static ItemStack craft(ServerLevel level, String... grid) {
		CraftingInput input = CraftingInput.of(3, 3, IntStream.range(0, 9).mapToObj(i -> slot(grid, i)).toList());
		return level.recipeAccess().getRecipeFor(RecipeType.CRAFTING, input, level)
			.map(recipe -> recipe.value().assemble(input))
			.orElse(ItemStack.EMPTY);
	}

	private static ItemStack slot(String[] grid, int slot) {
		return slot >= grid.length || grid[slot].isEmpty() ? ItemStack.EMPTY : Compat.stack(grid[slot], 1);
	}
}

package io.github.isensehostility.hiddentalents;

import net.minecraft.world.item.ItemStack;

/** Puts the ingredients on a crafting table and looks at what comes out. */
final class RecipeTests {
	private RecipeTests() {
	}

	static void register() {
		craft("poisonous_potato.ferment", "fermented_spider_eye", 1, "poisonous_potato", "sugar", "brown_mushroom");
		craft("dead_bush.brown_dye", "brown_dye", 1, "dead_bush");
		craft("sculk_vein.regrow", "sculk", 1, "sculk_vein", "sculk_vein", "", "sculk_vein", "sculk_vein");
		craft("prismarine_crystals.sea_pickle", "sea_pickle", 2, "prismarine_crystals", "kelp");
		craft("dragon_breath.end_stone", "end_stone", 8, "cobblestone", "cobblestone", "cobblestone", "cobblestone", "dragon_breath", "cobblestone", "cobblestone", "cobblestone", "cobblestone");
		craft("rabbit_hide.bundle", "bundle", 1, "string", "rabbit_hide", "string", "rabbit_hide", "", "rabbit_hide", "rabbit_hide", "rabbit_hide", "rabbit_hide");
		craft("rabbit_hide.bookbinding", "book", 1, "paper", "paper", "paper", "rabbit_hide");
		craft("phantom_membrane.dim_glass", "tinted_glass", 2, "", "phantom_membrane", "", "phantom_membrane", "glass", "phantom_membrane", "", "phantom_membrane", "");
		craft("glow_ink_sac.spectral", "spectral_arrow", 8, "arrow", "arrow", "arrow", "arrow", "glow_ink_sac", "arrow", "arrow", "arrow", "arrow");
		craft("armadillo_scute.chainmail", "chainmail_helmet", 1, "iron_nugget", "armadillo_scute", "iron_nugget", "iron_nugget", "", "iron_nugget");
		craft("armadillo_scute.chainmail", "chainmail_chestplate", 1, "iron_nugget", "", "iron_nugget", "iron_nugget", "armadillo_scute", "iron_nugget", "iron_nugget", "iron_nugget", "iron_nugget");
		craft("armadillo_scute.chainmail", "chainmail_leggings", 1, "iron_nugget", "armadillo_scute", "iron_nugget", "iron_nugget", "", "iron_nugget", "iron_nugget", "", "iron_nugget");
		craft("armadillo_scute.chainmail", "chainmail_boots", 1, "iron_nugget", "", "iron_nugget", "iron_nugget", "armadillo_scute", "iron_nugget");
		craft("popped_chorus_fruit.pearl", "ender_pearl", 1, "", "popped_chorus_fruit", "", "popped_chorus_fruit", "emerald", "popped_chorus_fruit", "", "popped_chorus_fruit", "");
		craft("torchflower.torches", "torch", 8, "torchflower", "", "", "stick");
	}

	/** The grid from the top left. An empty string is an empty slot. */
	private static void craft(String talent, String result, int count, String... grid) {
		SelfTest.test(talent, stage -> {
			ItemStack made = TestCompat.craft(stage.level, grid);
			stage.equal("result", count + " " + result, made.getCount() + " " + Compat.id(made.getItem()));
		});
	}
}

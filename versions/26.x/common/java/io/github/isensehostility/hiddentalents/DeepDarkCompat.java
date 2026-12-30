package io.github.isensehostility.hiddentalents;

import net.minecraft.core.GlobalPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.TagValueOutput;

/** What only {@link DeepDarkTalents} needs, for this Minecraft version. */
final class DeepDarkCompat {
	/** The delay of items that nobody can ever pick up. */
	private static final int NEVER = 32767;

	private DeepDarkCompat() {
	}

	/** The id of the dimension, such as "the_nether". */
	static String dimension(GlobalPos place) {
		var id = place.dimension().identifier();
		return id.getNamespace().equals("minecraft") ? id.getPath() : id.toString();
	}

	/** Whether an item on the ground can't be picked up at all, or only by another player. It only says so when it's saved. */
	static boolean isReserved(ItemEntity item, Player player) {
		TagValueOutput output = TagValueOutput.createWithoutContext(ProblemReporter.DISCARDING);
		item.saveWithoutId(output);
		CompoundTag saved = output.buildResult();
		return saved.getShortOr("PickupDelay", (short) 0) == NEVER
			|| saved.read("Owner", UUIDUtil.CODEC).filter(owner -> !owner.equals(player.getUUID())).isPresent();
	}

	/** For so many ticks, the player can't use items of this kind. */
	static void coolDown(Player player, ItemStack stack, int ticks) {
		player.getCooldowns().addCooldown(stack, ticks);
	}
}

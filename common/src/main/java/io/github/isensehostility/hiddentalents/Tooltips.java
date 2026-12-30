package io.github.isensehostility.hiddentalents;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** Lists an item's talents in its tooltip. Client only. */
public final class Tooltips {
	private record Line(String name, String how) {
	}

	/** Item id to talents, recipes included. The file is made from talents.json, see scripts/generate.py. */
	private static final Map<String, List<Line>> LINES = read();

	private Tooltips() {
	}

	private static Map<String, List<Line>> read() {
		Map<String, List<Line>> lines = new HashMap<>();
		try (var reader = new BufferedReader(new InputStreamReader(Tooltips.class.getResourceAsStream("/hiddentalents_tooltips.txt"), StandardCharsets.UTF_8))) {
			for (String text; (text = reader.readLine()) != null;) {
				String[] parts = text.split(" ");
				lines.computeIfAbsent(parts[0], id -> new java.util.ArrayList<>()).add(new Line(parts[1], parts[2]));
			}
		} catch (IOException error) {
			Config.LOGGER.warn("No tooltips", error);
		}
		return lines;
	}

	public static void add(ItemStack stack, List<Component> tooltip) {
		String id = stack.isEmpty() ? "" : Compat.id(stack.getItem());
		List<Line> lines = LINES.get(id);
		if (lines == null) {
			return;
		}
		if (!ClientCompat.isShiftDown()) {
			tooltip.add(Component.translatable("tooltip.hiddentalents.more").withStyle(ChatFormatting.GOLD));
			return;
		}
		tooltip.add(Component.translatable("tooltip.hiddentalents.title").withStyle(ChatFormatting.GOLD));
		for (Line line : lines) {
			tooltip.add(Component.literal(" ")
				.append(Component.translatable("tooltip.hiddentalents.how." + line.how).withStyle(ChatFormatting.YELLOW))
				.append(" ")
				.append(Component.translatable("talent.hiddentalents." + id + "." + line.name).withStyle(ChatFormatting.GRAY)));
		}
	}
}

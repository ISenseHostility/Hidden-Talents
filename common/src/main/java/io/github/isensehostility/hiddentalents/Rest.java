package io.github.isensehostility.hiddentalents;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import net.minecraft.world.entity.player.Player;

/** Which talents are resting for which player, and until when. Forgotten when the server stops. */
final class Rest {
	private record Key(UUID player, String talent) {
	}

	private static final Map<Key, Long> UNTIL = new HashMap<>();

	private Rest() {
	}

	/** In ticks. */
	static int left(Player player, String talent) {
		return (int) Math.max(0, UNTIL.getOrDefault(new Key(player.getUUID(), talent), 0L) - Timeline.now());
	}

	static void start(Player player, String talent, int ticks) {
		UNTIL.values().removeIf(until -> until <= Timeline.now());
		UNTIL.put(new Key(player.getUUID(), talent), Timeline.now() + ticks);
	}

	static void clear() {
		UNTIL.clear();
	}
}

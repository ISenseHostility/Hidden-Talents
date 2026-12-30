package io.github.isensehostility.hiddentalents;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.animal.equine.AbstractHorse;

/** What only the tests of the magic talents need, for this Minecraft version. */
final class MagicTestCompat {
	private MagicTestCompat() {
	}

	/** Tames a horse the way it looks to a client, which never learns whose it is. */
	static void tameHorse(Entity horse) {
		((AbstractHorse) horse).setTamed(true);
	}
}

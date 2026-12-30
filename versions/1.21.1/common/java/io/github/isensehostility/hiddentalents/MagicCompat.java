package io.github.isensehostility.hiddentalents;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** What only the magic talents need, for this Minecraft version. */
final class MagicCompat {
	private MagicCompat() {
	}

	/** The purple particles of dragon's breath, in a cloud of this size around a spot. */
	static void dragonBreath(ServerLevel level, Vec3 at, int count, double spread, double speed) {
		Compat.sendParticles(level, "dragon_breath", at, count, spread, spread, spread, speed);
	}
}

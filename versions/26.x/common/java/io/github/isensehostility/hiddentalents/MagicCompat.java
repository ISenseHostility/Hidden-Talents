package io.github.isensehostility.hiddentalents;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.PowerParticleOption;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** What only the magic talents need, for this Minecraft version. */
final class MagicCompat {
	private MagicCompat() {
	}

	/** The purple particles of dragon's breath, in a cloud of this size around a spot. They come with a power in this version. */
	static void dragonBreath(ServerLevel level, Vec3 at, int count, double spread, double speed) {
		level.sendParticles(PowerParticleOption.create(ParticleTypes.DRAGON_BREATH, 1), at.x, at.y, at.z, count, spread, spread, spread, speed);
	}
}

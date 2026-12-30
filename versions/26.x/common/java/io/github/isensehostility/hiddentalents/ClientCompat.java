package io.github.isensehostility.hiddentalents;

/** The same as {@link Compat}, for what only a client has. A server must never load this class. */
final class ClientCompat {
	private ClientCompat() {
	}

	static boolean isShiftDown() {
		return net.minecraft.client.Minecraft.getInstance().hasShiftDown();
	}
}

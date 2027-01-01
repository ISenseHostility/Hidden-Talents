package io.github.isensehostility.hiddentalents;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.function.Predicate;

import com.google.common.collect.ImmutableList;
import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Where a test plays: a stone floor high up in the sky, 17 blocks across, with a new fake player in the middle, looking
 * south. Coordinates are relative to the player's feet, so {@code at(0, -1, 0)} is the floor below them.
 */
final class Stage {
	private static final BlockPos CENTER = new BlockPos(8, 200, 8);
	private static final int SIZE = 8;

	final ServerLevel level;
	ServerPlayer player;
	/** Where the player may not change anything or hurt anyone, as if a mod protected it. */
	Predicate<BlockPos> land = pos -> false;
	final List<String> problems = new ArrayList<>();

	Stage(ServerLevel level) {
		this.level = level;
		FakePlayers.protect(pos -> land.test(pos));
	}

	static void load(ServerLevel level) {
		for (int x = -1; x <= 1; x++) {
			for (int z = -1; z <= 1; z++) {
				level.setChunkForced((CENTER.getX() >> 4) + x, (CENTER.getZ() >> 4) + z, true);
			}
		}
	}

	/** Cleans up after the last test and brings in a player who has never done anything. */
	void reset() {
		problems.clear();
		land = pos -> false;
		HiddenTalents.serverStopped();
		Act.lastMessage = "";
		for (Entity entity : level.getEntitiesOfClass(Entity.class, new AABB(CENTER).inflate(48))) {
			entity.discard();
		}
		for (BlockPos pos : BlockPos.betweenClosed(CENTER.offset(-SIZE, -4, -SIZE), CENTER.offset(SIZE, 10, SIZE))) {
			String block = pos.getY() == CENTER.getY() - 1 ? "stone" : "air";
			if (!Compat.id(level.getBlockState(pos).getBlock()).equals(block)) {
				level.setBlock(pos, Compat.block(block).defaultBlockState(), 2);
			}
		}
		Compat.setRain(level, false, 12000);
		player = FakePlayers.create(level, new GameProfile(UUID.randomUUID(), "Understudy"));
		player.setPos(Vec3.atBottomCenterOf(CENTER));
		player.setYRot(0);
		player.setXRot(0);
		player.setOnGround(true);
		player.setHealth(player.getMaxHealth());
	}

	// ---- setting the scene

	BlockPos at(int x, int y, int z) {
		return CENTER.offset(x, y, z);
	}

	Vec3 middle(int x, int y, int z) {
		return Vec3.atCenterOf(at(x, y, z));
	}

	void set(BlockPos pos, String block) {
		set(pos, Compat.block(block).defaultBlockState());
	}

	void set(BlockPos pos, BlockState state) {
		level.setBlock(pos, state, 3);
	}

	BlockState state(BlockPos pos) {
		return level.getBlockState(pos);
	}

	String block(BlockPos pos) {
		return Compat.id(state(pos).getBlock());
	}

	/** Puts something in the main hand. */
	ItemStack hold(String item, int count) {
		return hold(Compat.stack(item, count));
	}

	ItemStack hold(ItemStack stack) {
		player.setItemInHand(InteractionHand.MAIN_HAND, stack);
		return stack;
	}

	void offhand(String item) {
		player.setItemInHand(InteractionHand.OFF_HAND, Compat.stack(item, 1));
	}

	/** Puts something in the inventory, but not in a hand. */
	void carry(String item, int count) {
		player.getInventory().setItem(20 + (int) java.util.stream.IntStream.range(20, 30).filter(i -> !player.getInventory().getItem(i).isEmpty()).count(), Compat.stack(item, count));
	}

	/** A mob that stays where it is, in the middle of that block. */
	Mob summon(String type, int x, int y, int z) {
		Mob mob = (Mob) spawn(type, x, y, z);
		mob.setNoAi(true);
		mob.setPersistenceRequired();
		return mob;
	}

	/** Fake players refuse to ride anything, so this doesn't ask them. There's only one field of this type. */
	void seat(Mob mob, Entity... riders) {
		try {
			for (Field field : Entity.class.getDeclaredFields()) {
				if (field.getType() == ImmutableList.class) {
					field.setAccessible(true);
					field.set(mob, ImmutableList.copyOf(riders));
				}
			}
		} catch (ReflectiveOperationException error) {
			throw new IllegalStateException(error);
		}
	}

	Entity spawn(String type, int x, int y, int z) {
		Entity entity = TestCompat.create(level, type);
		entity.setPos(Vec3.atBottomCenterOf(at(x, y, z)));
		level.addFreshEntity(entity);
		return entity;
	}

	/** For mobs that hit or chase each other, or else they fall off sooner or later. */
	void fence() {
		for (BlockPos pos : BlockPos.betweenClosed(at(-SIZE, 0, -SIZE), at(SIZE, 2, SIZE))) {
			if (Math.abs(pos.getX() - CENTER.getX()) == SIZE || Math.abs(pos.getZ() - CENTER.getZ()) == SIZE) {
				set(pos, "glass");
			}
		}
	}

	/**
	 * Light is worked out on another thread, which only starts when there is time left between two ticks. On a busy computer,
	 * that can take longer than the ticks a test waits, so this starts it.
	 */
	void waitForSky(boolean visible) {
		try {
			for (int i = 0; i < 200 && level.canSeeSkyFromBelowWater(BlockPos.containing(player.getEyePosition())) != visible; i++) {
				level.getChunkSource().getLightEngine().tryScheduleUpdate();
				Thread.sleep(10);
			}
		} catch (InterruptedException error) {
			throw new IllegalStateException(error);
		}
	}

	List<Mob> mobs() {
		return level.getEntitiesOfClass(Mob.class, new AABB(CENTER).inflate(24));
	}

	/** Everything from this far east of the middle belongs to somebody else. */
	void protectEast(int x) {
		land = pos -> pos.getX() >= CENTER.getX() + x;
	}

	void look(float yaw, float pitch) {
		player.setYRot(yaw);
		player.setYHeadRot(yaw);
		player.setXRot(pitch);
	}

	void sneak(boolean sneaking) {
		player.setShiftKeyDown(sneaking);
	}

	// ---- acting, the way Minecraft does it when the packet of a right-click comes in

	void use() {
		player.gameMode.useItem(player, level, player.getMainHandItem(), InteractionHand.MAIN_HAND);
	}

	/** Whether the item gets to do its own thing after that, like being eaten. */
	boolean useOn(BlockPos pos, Direction face) {
		Vec3 spot = Vec3.atCenterOf(pos).add(face.getStepX() * 0.5, face.getStepY() * 0.5, face.getStepZ() * 0.5);
		return !player.gameMode.useItemOn(player, level, player.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(spot, face, pos, false)).consumesAction();
	}

	boolean useOn(BlockPos pos) {
		return useOn(pos, Direction.UP);
	}

	void useOn(Entity entity) {
		FakePlayers.interact(player, entity, InteractionHand.MAIN_HAND);
	}

	/** Fake players don't tick. This does for the passive talents what two seconds of ticks would. */
	void passive() {
		for (int i = 0; i < 40; i++) {
			player.tickCount++;
			HiddenTalents.playerTick(player);
		}
	}

	// ---- checking

	/** As if the last message was a while ago. */
	void forgetMessage() {
		Act.lastMessage = "";
		Act.clear();
	}

	/** What the player last read above the hotbar. */
	String message() {
		return Act.lastMessage;
	}

	int count(String item) {
		int count = 0;
		for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
			ItemStack stack = player.getInventory().getItem(slot);
			if (!stack.isEmpty() && Compat.id(stack.getItem()).equals(item)) {
				count += stack.getCount();
			}
		}
		return count;
	}

	/** How many of an item lie around. */
	int dropped(String item) {
		return level.getEntitiesOfClass(ItemEntity.class, new AABB(CENTER).inflate(24), e -> Compat.id(e.getItem().getItem()).equals(item))
			.stream().mapToInt(e -> e.getItem().getCount()).sum();
	}

	boolean has(LivingEntity who, String effect, int effectLevel) {
		return Compat.effectLevel(who, effect) == effectLevel;
	}

	void check(String what, boolean ok) {
		if (!ok) {
			problems.add(what);
		}
	}

	void equal(String what, Object wanted, Object found) {
		check(what + ": wanted " + wanted + ", found " + found, wanted.equals(found));
	}
}

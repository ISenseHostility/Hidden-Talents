package io.github.isensehostility.hiddentalents;

import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Predicate;
import java.util.stream.Stream;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.CakeBlock;
import net.minecraft.world.level.block.CandleCakeBlock;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.DiodeBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.DragonEggBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.FlowerPotBlock;
import net.minecraft.world.level.block.LeverBlock;
import net.minecraft.world.level.block.NoteBlock;
import net.minecraft.world.level.block.RespawnAnchorBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/** Who does what with which item, and the things talents do all the time. */
final class Act {
	/** Blocks without a screen or a block entity that still do something when they are clicked. */
	private static final List<Class<? extends Block>> CLICKABLE = List.of(DoorBlock.class, TrapDoorBlock.class, FenceGateBlock.class, ButtonBlock.class,
		LeverBlock.class, NoteBlock.class, RespawnAnchorBlock.class, DiodeBlock.class, DragonEggBlock.class, CakeBlock.class,
		CandleCakeBlock.class, FlowerPotBlock.class, SweetBerryBushBlock.class);
	/** When each player was last told something that is worth reading to the end. */
	private static final Map<UUID, Long> TOLD = new HashMap<>();
	/** For the tests. */
	static String lastMessage = "";

	private record Asked(Mob mob, BlockPos where) {
	}

	/** Which mobs may be attacked where. Clouds look at the same ones several times a second. */
	private final Map<Asked, Boolean> asked = new HashMap<>();
	/** And where things may be taken from. They often lie in heaps. */
	private final Map<BlockPos, Boolean> takes = new HashMap<>();
	final Player player;
	final Level level;
	final InteractionHand hand;
	/** What is in the hand, or for passive talents the item itself. */
	final ItemStack stack;
	private final BlockHitResult hit;
	private final Entity entity;

	Act(Player player, Level level, InteractionHand hand, ItemStack stack, BlockHitResult hit, Entity entity) {
		this.player = player;
		this.level = level;
		this.hand = hand;
		this.stack = stack;
		this.hit = hit;
		this.entity = entity;
	}

	boolean isClient() {
		return Compat.isClient(level);
	}

	/** Only in what a talent does, never in its conditions. */
	ServerLevel server() {
		return (ServerLevel) level;
	}

	ServerPlayer serverPlayer() {
		return (ServerPlayer) player;
	}

	// ---- the target

	BlockPos pos() {
		return hit.getBlockPos();
	}

	Direction face() {
		return hit.getDirection();
	}

	BlockState state() {
		return level.getBlockState(pos());
	}

	/** Whether the clicked block has one of these ids. */
	boolean isBlock(String... ids) {
		return List.of(ids).contains(Compat.id(state().getBlock()));
	}

	/** Whether the clicked block does nothing by itself when it is clicked, as far as one can tell. */
	boolean isPlainBlock() {
		BlockState state = state();
		return level.getBlockEntity(pos()) == null && state.getMenuProvider(level, pos()) == null
			&& !isBlock("redstone_wire") && CLICKABLE.stream().noneMatch(type -> type.isInstance(state.getBlock()))
			&& !(state.getBlock() instanceof ComposterBlock && state.getValue(ComposterBlock.LEVEL) == ComposterBlock.READY);
	}

	Entity entity() {
		return entity;
	}

	/** Whether the clicked entity has one of these ids. */
	boolean isEntity(String... ids) {
		return List.of(ids).contains(Compat.id(entity.getType()));
	}

	/** The clicked entity, if it is a mob. */
	Mob mob() {
		return (Mob) entity;
	}

	/** Mobs that unfriendly talents work on: nobody's pets, nothing that a player is riding, and none of the ones in the tag hiddentalents:unimpressed. */
	boolean isTarget() {
		return entity instanceof Mob mob && canTarget(mob);
	}

	/** An allay with empty hands takes whatever it is given. */
	boolean isGift() {
		return isEntity("allay") && mob().getMainHandItem().isEmpty();
	}

	boolean canTarget(Mob mob) {
		return mob.isAlive() && !Compat.isPet(mob) && !Compat.isUnimpressed(mob) && !mob.hasPassenger(Player.class::isInstance);
	}

	/** Whether the player may change the block there. For talents that reach further than the clicked block. Server only. */
	boolean mayEdit(BlockPos pos) {
		return player.mayBuild() && level.mayInteract(player, pos) && player.mayUseItemAt(pos, Direction.UP, stack)
			&& HiddenTalents.protection().mayChange(serverPlayer(), server(), pos);
	}

	/** Whether the player could also hit this mob where it is. Server only. */
	boolean mayAttack(Mob mob) {
		return asked.computeIfAbsent(new Asked(mob, mob.blockPosition()), key -> HiddenTalents.protection().mayAttack(serverPlayer(), mob));
	}

	/** Whether the player may have what lies around there. For items and experience that a talent fetches from afar. Server only. */
	boolean mayTakeFrom(BlockPos pos) {
		// No spawn protection here: that leaves things on the ground to whoever walks by.
		return takes.computeIfAbsent(pos, key -> HiddenTalents.protection().mayChange(serverPlayer(), server(), pos));
	}

	/** Tells the player why nothing happens. Returns false, like a talent that didn't work out. */
	boolean refuse() {
		say("protected", "This land is protected");
		return false;
	}

	/** Mobs around a spot, nearest or not. Leaves out the ones {@link #canTarget} does, and those on protected land. Server only. */
	List<Mob> targetsAround(Vec3 center, double radius) {
		return targetsAround(center, radius, mob -> true);
	}

	List<Mob> targetsAround(Vec3 center, double radius, Predicate<Mob> wanted) {
		return level.getEntitiesOfClass(Mob.class, AABB.ofSize(center, radius * 2, radius * 2, radius * 2),
			mob -> mob.distanceToSqr(center) <= radius * radius && canTarget(mob) && wanted.test(mob)).stream().filter(this::mayAttack).toList();
	}

	/** Players around a spot, the one who acts included. */
	List<Player> playersAround(Vec3 center, double radius) {
		return Stream.concat(Stream.of(player), level.players().stream())
			.filter(other -> !other.isSpectator() && other.distanceToSqr(center) <= radius * radius)
			.distinct()
			.map(Player.class::cast)
			.toList();
	}

	// ---- the item

	boolean emptyHand() {
		return stack.isEmpty();
	}

	/** Whether the item in the hand has one of these ids. */
	boolean holds(String... ids) {
		return !stack.isEmpty() && List.of(ids).contains(Compat.id(stack.getItem()));
	}

	/** Uses up one of the item in the hand, except in creative mode. */
	void consume() {
		if (!player.getAbilities().instabuild) {
			stack.shrink(1);
		}
	}

	/** Uses up one, and gives back what it came in, such as a bottle. */
	void consumeAndReturn(String container) {
		if (!player.getAbilities().instabuild) {
			stack.shrink(1);
			give(Compat.stack(container, 1));
		}
	}

	/** Into the inventory, or at the player's feet if that is full. */
	void give(ItemStack given) {
		if (!player.getInventory().add(given)) {
			dropAt(player.position(), given);
		}
	}

	/** Puts it into the world at the clicked block, or at the entity. */
	void drop(ItemStack dropped) {
		dropAt(entity != null ? entity.position() : hit != null ? Vec3.atCenterOf(pos().relative(face())) : player.position(), dropped);
	}

	private void dropAt(Vec3 at, ItemStack dropped) {
		var item = new ItemEntity(level, at.x, at.y, at.z, dropped);
		item.setDefaultPickUpDelay();
		level.addFreshEntity(item);
	}

	/** The first stack of an item anywhere on the player, or an empty one. */
	static ItemStack find(Player player, String id) {
		return find(player, stack -> Compat.id(stack.getItem()).equals(id));
	}

	static ItemStack find(Player player, Predicate<ItemStack> wanted) {
		var inventory = player.getInventory();
		for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
			ItemStack stack = inventory.getItem(slot);
			if (!stack.isEmpty() && wanted.test(stack)) {
				return stack;
			}
		}
		return ItemStack.EMPTY;
	}

	/** How many of an item the player carries. Endless in creative mode. */
	int count(String id) {
		if (player.getAbilities().instabuild) {
			return Integer.MAX_VALUE;
		}
		var inventory = player.getInventory();
		int count = 0;
		for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
			ItemStack stack = inventory.getItem(slot);
			if (!stack.isEmpty() && Compat.id(stack.getItem()).equals(id)) {
				count += stack.getCount();
			}
		}
		return count;
	}

	/** Takes items from the inventory, except in creative mode. Check {@link #count} first. */
	void take(String id, int amount) {
		if (player.getAbilities().instabuild) {
			return;
		}
		while (amount > 0) {
			ItemStack stack = find(player, id);
			if (stack.isEmpty()) {
				return;
			}
			int taken = Math.min(amount, stack.getCount());
			stack.shrink(taken);
			amount -= taken;
		}
	}

	/** The most worn of the armor pieces that the player wears and that are wanted, or an empty stack. */
	ItemStack mostWornArmor(Predicate<ItemStack> wanted) {
		return Stream.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET)
			.map(player::getItemBySlot)
			.filter(piece -> piece.isDamaged() && wanted.test(piece))
			.max(Comparator.comparingInt(ItemStack::getDamageValue))
			.orElse(ItemStack.EMPTY);
	}

	static void repair(ItemStack worn, int durability) {
		worn.setDamageValue(Math.max(0, worn.getDamageValue() - durability));
	}

	// ---- what others see and hear

	/** A line of text above the hotbar. Players without the mod see the English one. */
	void say(String key, String english, Object... values) {
		TOLD.put(player.getUUID(), Timeline.now());
		show(key, english, values);
	}

	/** How long a talent still rests. While the button is down this comes several times a second, so it lets the last message finish first. */
	void sayResting(int ticks) {
		if (Timeline.now() - TOLD.getOrDefault(player.getUUID(), Long.MIN_VALUE / 2) >= 40) {
			show("resting", "Not ready yet: %s left", time(ticks));
		}
	}

	static void clear() {
		TOLD.clear();
	}

	private void show(String key, String english, Object... values) {
		Component message = Component.translatableWithFallback("message." + HiddenTalents.MOD_ID + "." + key, english, values);
		lastMessage = message.getString();
		Compat.showOverlay(player, message);
	}

	/** At the player, for everyone nearby. */
	void sound(String id, float volume, float pitch) {
		soundAt(player.position(), id, volume, pitch);
	}

	void soundAt(Vec3 at, String id, float volume, float pitch) {
		Compat.playSound(server(), at, id, volume, pitch);
	}

	/** Particles in a cloud of this size around a spot. */
	void particles(String id, Vec3 at, int count, double spread, double speed) {
		Compat.sendParticles(server(), id, at, count, spread, spread, spread, speed);
	}

	// ---- effects

	/** Replaces nothing stronger. Level 1 is the effect without a number behind it. */
	static void effect(LivingEntity who, String id, double seconds, int effectLevel) {
		Compat.addEffect(who, id, (int) Math.round(seconds * 20), effectLevel - 1, true);
	}

	/** For passive talents: no particles, and it stays long enough to not flicker. */
	static void aura(LivingEntity who, String id, double seconds, int effectLevel) {
		Compat.addEffect(who, id, (int) Math.round(seconds * 20), effectLevel - 1, false);
	}

	/** Makes a mob lose sight of whoever it is after. */
	static void forget(Mob mob) {
		mob.setTarget(null);
		Compat.forgetTarget(mob);
	}

	/** 65 seconds are 1:05. */
	private static Component time(int ticks) {
		int seconds = (ticks + 19) / 20;
		return seconds >= 60 ? Component.literal(String.format("%d:%02d", seconds / 60, seconds % 60))
			: Component.translatableWithFallback("message." + HiddenTalents.MOD_ID + ".seconds", "%s s", seconds);
	}

	/** For example "north-east". */
	static Component direction(double dx, double dz) {
		String[] names = {"south", "south-west", "west", "north-west", "north", "north-east", "east", "south-east"};
		int index = Math.floorMod((int) Math.round(Math.toDegrees(Math.atan2(-dx, dz)) / 45), 8);
		return Component.translatableWithFallback("message." + HiddenTalents.MOD_ID + ".direction." + names[index].replace('-', '_'), names[index]);
	}

}

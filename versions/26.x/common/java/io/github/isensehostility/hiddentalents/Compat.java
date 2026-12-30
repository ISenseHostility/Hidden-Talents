package io.github.isensehostility.hiddentalents;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.animal.camel.Camel;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.animal.equine.AbstractHorse;
import net.minecraft.world.entity.animal.goat.Goat;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.phys.Vec3;

/** Everything that is spelled differently in this Minecraft version. Ids of Minecraft's own things go without "minecraft:". */
final class Compat {
	private static final TagKey<EntityType<?>> UNIMPRESSED = TagKey.create(Registries.ENTITY_TYPE, key(HiddenTalents.MOD_ID + ":unimpressed"));
	private static final TagKey<Structure> MONUMENTS = TagKey.create(Registries.STRUCTURE, key(HiddenTalents.MOD_ID + ":ocean_monuments"));

	private static final Identifier ANCHOR = key(HiddenTalents.MOD_ID + ":heavy_core_anchor");

	private Compat() {
	}

	// ---- ids

	private static Identifier key(String id) {
		return Identifier.parse(id);
	}

	private static String shorten(Identifier id) {
		return id.getNamespace().equals("minecraft") ? id.getPath() : id.toString();
	}

	static String id(Item item) {
		return shorten(BuiltInRegistries.ITEM.getKey(item));
	}

	static String id(Block block) {
		return shorten(BuiltInRegistries.BLOCK.getKey(block));
	}

	static String id(EntityType<?> type) {
		return shorten(BuiltInRegistries.ENTITY_TYPE.getKey(type));
	}

	/** Whether this version has an item with this id. */
	static boolean hasItem(String id) {
		return BuiltInRegistries.ITEM.containsKey(key(id));
	}

	static boolean hasBlock(String id) {
		return BuiltInRegistries.BLOCK.containsKey(key(id));
	}

	static ItemStack stack(String id, int count) {
		return new ItemStack(BuiltInRegistries.ITEM.getValue(key(id)), count);
	}

	static Block block(String id) {
		return BuiltInRegistries.BLOCK.getValue(key(id));
	}

	// ---- the world

	static boolean isClient(Level level) {
		return level.isClientSide();
	}

	static void playSound(ServerLevel level, Vec3 at, String id, float volume, float pitch) {
		SoundEvent sound = BuiltInRegistries.SOUND_EVENT.getValue(key(id));
		if (sound == null) {
			throw new IllegalArgumentException("no sound " + id);
		}
		level.playSound(null, at.x, at.y, at.z, sound, SoundSource.PLAYERS, volume, pitch);
	}

	static void sendParticles(ServerLevel level, String id, Vec3 at, int count, double dx, double dy, double dz, double speed) {
		if (!(BuiltInRegistries.PARTICLE_TYPE.getValue(key(id)) instanceof SimpleParticleType particle)) {
			throw new IllegalArgumentException("no simple particle " + id);
		}
		level.sendParticles(particle, at.x, at.y, at.z, count, dx, dy, dz, speed);
	}

	/** Ticks since the first morning, whatever the dimension. */
	static long dayTime(Level level) {
		return level.getOverworldClockTime();
	}

	static boolean isRaining(ServerLevel level) {
		return level.getWeatherData().isRaining();
	}

	/** Ticks until the rain starts or stops by itself. */
	static int weatherLeft(ServerLevel level) {
		var weather = level.getWeatherData();
		return Math.max(weather.getClearWeatherTime(), weather.getRainTime());
	}

	static void setRain(ServerLevel level, boolean rain, int ticks) {
		var weather = level.getWeatherData();
		weather.setClearWeatherTime(rain ? 0 : ticks);
		weather.setRainTime(rain ? ticks : 0);
		weather.setThunderTime(rain ? ticks : 0);
		weather.setRaining(rain);
		weather.setThundering(false);
	}

	/** Where the nearest ocean monument is, or null. This can take a moment. */
	static BlockPos findMonument(ServerLevel level, BlockPos from) {
		return level.findNearestMapStructure(MONUMENTS, from, 50, false);
	}

	// ---- items

	/** Wears down the tool in a hand. */
	static void wear(ItemStack stack, Player player, InteractionHand hand, int amount) {
		stack.hurtAndBreak(amount, player, hand);
	}

	/** What a furnace makes of one of these, or an empty stack. */
	static ItemStack smelt(ServerLevel level, ItemStack stack) {
		SingleRecipeInput input = new SingleRecipeInput(stack.copyWithCount(1));
		return level.recipeAccess().getRecipeFor(RecipeType.SMELTING, input, level)
			.map(recipe -> recipe.value().assemble(input))
			.orElse(ItemStack.EMPTY);
	}

	/** Whether this is a drinkable potion that does something. */
	static boolean isPotion(ItemStack stack) {
		return stack.getItem() == Items.POTION && stack.getOrDefault(DataComponents.POTION_CONTENTS, PotionContents.EMPTY).hasEffects();
	}

	/** Arrows tipped with what is in a potion. */
	static ItemStack tipArrows(ItemStack potion, int count) {
		ItemStack arrows = new ItemStack(Items.TIPPED_ARROW, count);
		arrows.set(DataComponents.POTION_CONTENTS, potion.get(DataComponents.POTION_CONTENTS));
		return arrows;
	}

	// ---- living things

	static void addEffect(LivingEntity who, String id, int ticks, int amplifier, boolean particles) {
		who.addEffect(new MobEffectInstance(effect(id), ticks, amplifier, !particles, particles, true));
	}

	static boolean hasEffect(LivingEntity who, String id) {
		return who.hasEffect(effect(id));
	}

	/** Level 1 and up, or 0 without the effect. */
	static int effectLevel(LivingEntity who, String id) {
		MobEffectInstance active = who.getEffect(effect(id));
		return active == null ? 0 : active.getAmplifier() + 1;
	}

	static void removeEffect(LivingEntity who, String id) {
		who.removeEffect(effect(id));
	}

	static void removeHarmful(LivingEntity who) {
		for (MobEffectInstance active : java.util.List.copyOf(who.getActiveEffects())) {
			if (active.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) {
				who.removeEffect(active.getEffect());
			}
		}
	}

	private static Holder<MobEffect> effect(String id) {
		return BuiltInRegistries.MOB_EFFECT.get(key(id)).orElseThrow(() -> new IllegalArgumentException("no effect " + id));
	}

	/** Magic damage on behalf of a player. */
	static void hurt(ServerLevel level, Entity target, Player by, float amount) {
		target.hurtServer(level, level.damageSources().indirectMagic(by, by), amount);
	}

	static void ignite(Entity who, int seconds) {
		who.igniteForSeconds(seconds);
	}

	/** Gives a mob a push, on top of how it's moving. */
	static void push(Entity who, Vec3 push) {
		who.setDeltaMovement(who.getDeltaMovement().add(push));
		who.needsSync = true;
	}

	/** Moves a player within a dimension. */
	static void teleport(ServerPlayer player, ServerLevel level, Vec3 to) {
		player.teleportTo(level, to.x, to.y, to.z, java.util.Set.of(), player.getYRot(), player.getXRot(), false);
	}

	static void showOverlay(Player player, Component message) {
		player.sendOverlayMessage(message);
	}

	/** Whether it is anyone's pet. Unlike {@link #isPetOf}, clients know this for sure. */
	static boolean isPet(Entity entity) {
		return entity instanceof TamableAnimal pet && pet.isTame() || isTameHorse(entity);
	}

	/** Horses, donkeys, mules and llamas that someone tamed. A client can't tell who did. Camels only claim to be tame. */
	static boolean isTameHorse(Entity entity) {
		return entity instanceof AbstractHorse horse && horse.isTamed() && !(horse instanceof Camel);
	}

	static boolean isPetOf(Entity entity, Player player) {
		return entity instanceof TamableAnimal pet && pet.isOwnedBy(player)
			|| entity instanceof AbstractHorse horse && horse.isTamed() && player.getUUID().equals(horse.getOwnerReference() == null ? null : horse.getOwnerReference().getUUID());
	}

	/** Mobs that unfriendly talents don't work on. */
	static boolean isUnimpressed(Entity entity) {
		return entity.is(UNIMPRESSED);
	}

	static boolean isUndead(LivingEntity who) {
		return who.is(EntityTypeTags.UNDEAD);
	}

	/** Mobs with a brain remember their target there. */
	static void forgetTarget(Mob mob) {
		mob.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
		if (mob instanceof Warden warden) {
			warden.getEntityAngryAt().ifPresent(warden::clearAnger);
		}
	}

	/** Returns whether the goat still had one. */
	static boolean dropGoatHorn(Entity goat) {
		return goat instanceof Goat g && g.dropHorn();
	}

	/** One coal's worth of a right-click on a minecart with furnace. Uses up the coal in that hand. */
	static void feedFurnaceCart(Entity cart, Player player, InteractionHand hand) {
		cart.interact(player, hand, cart.position());
	}

	/** Switches full knockback resistance on or off. */
	static void setAnchored(Player player, boolean anchored) {
		AttributeInstance resistance = player.getAttribute(Attributes.KNOCKBACK_RESISTANCE);
		if (resistance == null || anchored == resistance.hasModifier(ANCHOR)) {
			return;
		}
		if (anchored) {
			resistance.addTransientModifier(new AttributeModifier(ANCHOR, 1.0, AttributeModifier.Operation.ADD_VALUE));
		} else {
			resistance.removeModifier(ANCHOR);
		}
	}
}

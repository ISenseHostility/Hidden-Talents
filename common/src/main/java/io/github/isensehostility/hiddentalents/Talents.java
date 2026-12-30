package io.github.isensehostility.hiddentalents;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The list of talents. The classes whose names end in Talents each add the ones of a few items. */
public final class Talents {
	static final List<Talent> ALL = new ArrayList<>();
	/** The ones that work without a click. */
	static final List<Talent> PASSIVE = new ArrayList<>();
	private static final Map<String, List<Talent>> CLICKS = new HashMap<>();

	private Talents() {
	}

	static void registerAll() {
		if (!ALL.isEmpty()) {
			return;
		}
		ForgottenTalents.register();
		DeepDarkTalents.register();
		WorkshopTalents.register();
		SeaTalents.register();
		MagicTalents.register();
		FieldTalents.register();
	}

	private static Talent add(String owner, String name, Talent.Trigger trigger) {
		Talent talent = new Talent(owner, name, trigger);
		if (!Compat.hasItem(owner)) {
			// This version doesn't have it yet. The rest of the code doesn't need to know.
			return talent;
		}
		ALL.add(talent);
		switch (trigger) {
			case OFFHAND, CARRY, LOOK -> PASSIVE.add(talent);
			default -> CLICKS.computeIfAbsent(key(owner, trigger), k -> new ArrayList<>()).add(talent);
		}
		return talent;
	}

	/** Right-click with the item, not aiming at anything that wants the click. */
	static Talent air(String item, String name) {
		return add(item, name, Talent.Trigger.AIR);
	}

	/** Right-click a block with the item. */
	static Talent block(String item, String name) {
		return add(item, name, Talent.Trigger.BLOCK);
	}

	/** Right-click an entity with the item. Never a player. */
	static Talent entity(String item, String name) {
		return add(item, name, Talent.Trigger.ENTITY);
	}

	/** Right-click the placed block. Use {@link Talent#when} to say what must be in the hand. */
	static Talent onBlock(String block, String name) {
		return add(block, name, Talent.Trigger.ON_BLOCK);
	}

	/** Right-click the entity. Use {@link Talent#when} to say what must be in the hand. */
	static Talent onEntity(String entity, String name) {
		return add(entity, name, Talent.Trigger.ON_ENTITY);
	}

	/** While the item is in the off hand. */
	static Talent offhand(String item, String name) {
		return add(item, name, Talent.Trigger.OFFHAND);
	}

	/** While the item is anywhere in the inventory. */
	static Talent carry(String item, String name) {
		return add(item, name, Talent.Trigger.CARRY);
	}

	/** While the item is being used. */
	static Talent look(String item, String name) {
		return add(item, name, Talent.Trigger.LOOK);
	}

	private static String key(String owner, Talent.Trigger trigger) {
		return owner + "/" + trigger;
	}

	/** Finds the first talent that fits and lets it happen. */
	static boolean perform(Act act, String owner, Talent.Trigger trigger) {
		for (Talent talent : CLICKS.getOrDefault(key(owner, trigger), List.of())) {
			if (Config.isOn(talent) && talent.fits(act)) {
				if (!act.isClient()) {
					talent.perform(act);
				}
				return true;
			}
		}
		return false;
	}
}

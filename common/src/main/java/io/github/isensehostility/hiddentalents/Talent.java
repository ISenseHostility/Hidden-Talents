package io.github.isensehostility.hiddentalents;

import java.util.function.Consumer;
import java.util.function.Predicate;

/**
 * One thing an item can do. {@code owner} is the id of the item, or of the placed block or entity for ON_BLOCK and
 * ON_ENTITY. The conditions decide on both sides whether the click is ours, so they may only look at what a client knows
 * as well. What happens then, happens on the server alone.
 */
final class Talent {
	enum Trigger {
		/** Right-click with the item, on nothing that wants the click. */
		AIR,
		/** Right-click a block with the item. */
		BLOCK,
		/** Right-click an entity with the item. */
		ENTITY,
		/** Right-click the placed block, with whatever {@link Talent#when} asks for. */
		ON_BLOCK,
		/** Right-click the entity. */
		ON_ENTITY,
		/** While it is in the off hand. */
		OFFHAND,
		/** While it is anywhere in the inventory. */
		CARRY,
		/** While it is being used, like a raised spyglass. */
		LOOK
	}

	private final String owner;
	private final String name;
	private final Trigger trigger;
	private Boolean sneaking;
	private Predicate<Act> condition = act -> true;
	private Predicate<Act> action = act -> false;
	private Consumer<Act> otherwise;
	private boolean hostile;
	private int rest;
	private int interval = 20;

	Talent(String owner, String name, Trigger trigger) {
		this.owner = owner;
		this.name = name;
		this.trigger = trigger;
	}

	/** Only while sneaking. */
	Talent sneaking() {
		sneaking = true;
		return this;
	}

	/** Only while not sneaking. */
	Talent standing() {
		sneaking = false;
		return this;
	}

	/** Checked on both sides. Several of these must all hold. */
	Talent when(Predicate<Act> more) {
		condition = condition.and(more);
		return this;
	}

	/**
	 * How long this player has to wait before doing it again. An item cooldown would block the item's other talents as well,
	 * and the loaders don't agree on whether they ask us about items that are on cooldown.
	 */
	Talent rest(int seconds) {
		rest = seconds * 20;
		return this;
	}

	/** For clicks on a mob that it wouldn't like: not on land where the player can't hit it either. */
	Talent hostile() {
		hostile = true;
		return this;
	}

	/** How often a passive talent is looked at, in ticks. */
	Talent every(int ticks) {
		interval = ticks;
		return this;
	}

	/** What happens on the server. Returns whether it worked out: if not, it needs no rest. */
	Talent does(Predicate<Act> what) {
		action = what;
		return this;
	}

	/** For passive talents: what happens at each look when the conditions don't hold. */
	Talent otherwise(Consumer<Act> what) {
		otherwise = what;
		return this;
	}

	String owner() {
		return owner;
	}

	/** For example {@code nautilus_shell.deep_breath}. */
	String id() {
		return owner + "." + name;
	}

	Trigger trigger() {
		return trigger;
	}

	int interval() {
		return interval;
	}

	Consumer<Act> otherwise() {
		return otherwise;
	}

	boolean fits(Act act) {
		return (sneaking == null || sneaking == act.player.isShiftKeyDown())
			&& condition.test(act);
	}

	/** Server only. */
	void perform(Act act) {
		if (hostile && !act.mayAttack(act.mob())) {
			act.refuse();
			return;
		}
		if (rest > 0) {
			int left = Rest.left(act.player, id());
			if (left > 0) {
				act.sayResting(left);
				return;
			}
		}
		if (action.test(act) && rest > 0) {
			Rest.start(act.player, id(), rest);
		}
	}
}

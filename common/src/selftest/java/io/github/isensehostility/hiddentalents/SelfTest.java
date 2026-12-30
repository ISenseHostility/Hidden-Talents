package io.github.isensehostility.hiddentalents;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

import net.minecraft.server.MinecraftServer;

/**
 * Tries out every talent on a real server and stops it again. Only in jars built with -Pselftest, and only with
 * -Dhiddentalents.selftest=true. scripts/smoke_test.py starts it and reads the lines it prints.
 */
public final class SelfTest {
	/** Steps with a pause in ticks before each. */
	static final class Test {
		private final String talent;
		private final List<Integer> pauses = new ArrayList<>(List.of(1));
		private final List<Consumer<Stage>> steps = new ArrayList<>();

		private Test(String talent, Consumer<Stage> step) {
			this.talent = talent;
			steps.add(step);
		}

		/** What to do some ticks later. Entities and effects need a tick or two to do anything. */
		Test after(int ticks, Consumer<Stage> step) {
			pauses.add(ticks);
			steps.add(step);
			return this;
		}
	}

	private static final List<Test> TESTS = new ArrayList<>();
	private static Stage stage;
	private static int test = -1;
	private static int step;
	private static int wait = 100;
	private static int failed;

	private SelfTest() {
	}

	/** Adds a test for a talent, such as "clock.hurry". One talent can have several. */
	static Test test(String talent, Consumer<Stage> first) {
		Test added = new Test(talent, first);
		// An item that this version doesn't have can't be tested.
		if (Compat.hasItem(talent.substring(0, talent.indexOf('.')))) {
			TESTS.add(added);
		}
		return added;
	}

	/** Once per server tick. */
	public static void tick(MinecraftServer server) {
		if (stage == null) {
			stage = new Stage(server.overworld());
			Stage.load(server.overworld());
			RecipeTests.register();
			ForgottenTests.register();
			DeepDarkTests.register();
			WorkshopTests.register();
			SeaTests.register();
			MagicTests.register();
			FieldTests.register();
			String only = System.getProperty("hiddentalents.selftest.only", "");
			TESTS.removeIf(t -> !t.talent.matches(only.isEmpty() ? ".*" : only));
			if (only.isEmpty()) {
				for (Talent talent : Talents.ALL) {
					if (TESTS.stream().noneMatch(t -> t.talent.equals(talent.id()))) {
						failed++;
						say("FAIL " + talent.id() + ": has no test");
					}
				}
			}
			return;
		}
		if (--wait > 0) {
			return;
		}
		if (test < 0 || step >= TESTS.get(test).steps.size()) {
			if (test >= 0) {
				finish();
			}
			test++;
			step = 0;
			if (test >= TESTS.size()) {
				say("DONE " + (TESTS.size() - failed) + " of " + TESTS.size() + " passed");
				server.halt(false);
				wait = Integer.MAX_VALUE;
				return;
			}
			stage.reset();
			wait = TESTS.get(test).pauses.get(0);
			return;
		}
		Test current = TESTS.get(test);
		try {
			current.steps.get(step).accept(stage);
		} catch (RuntimeException | LinkageError error) {
			error.printStackTrace();
			stage.problems.add("threw " + error);
			step = current.steps.size();
		}
		step++;
		wait = step < current.steps.size() ? current.pauses.get(step) : 1;
	}

	private static void finish() {
		String talent = TESTS.get(test).talent;
		if (stage.problems.isEmpty()) {
			say("PASS " + talent);
		} else {
			failed++;
			say("FAIL " + talent + ": " + String.join("; ", stage.problems));
		}
	}

	private static void say(String line) {
		System.out.println("[selftest] " + line);
	}
}

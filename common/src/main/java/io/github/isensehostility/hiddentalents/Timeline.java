package io.github.isensehostility.hiddentalents;

import java.util.ArrayList;
import java.util.List;

/** Things that go on for a while, such as a cloud of poison. They end early when the server stops. */
final class Timeline {
	private record Event(long start, long end, int interval, Runnable what) {
	}

	private static final List<Event> EVENTS = new ArrayList<>();
	private static long now;

	private Timeline() {
	}

	static long now() {
		return now;
	}

	/** Does something right away and then every few ticks, for as long as {@code duration}. */
	static void repeat(int interval, int duration, Runnable what) {
		what.run();
		EVENTS.add(new Event(now, now + duration, interval, what));
	}

	static void tick() {
		now++;
		// What happens may plan something new, so go through a copy.
		for (Event event : List.copyOf(EVENTS)) {
			if (now > event.end) {
				EVENTS.remove(event);
			} else if ((now - event.start) % event.interval == 0) {
				event.what.run();
			}
		}
	}

	static void clear() {
		EVENTS.clear();
	}
}

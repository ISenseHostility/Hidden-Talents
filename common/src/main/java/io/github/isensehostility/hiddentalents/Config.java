package io.github.isensehostility.hiddentalents;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Properties;
import java.util.Set;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** config/hiddentalents.properties: one line per talent, to switch it off with. The server's file counts. */
final class Config {
	static final Logger LOGGER = LoggerFactory.getLogger("Hidden Talents");
	private static final Set<String> OFF = new HashSet<>();

	private Config() {
	}

	static boolean isOn(Talent talent) {
		return !OFF.contains(talent.id());
	}

	static void load(Path folder) {
		OFF.clear();
		Path file = folder.resolve(HiddenTalents.MOD_ID + ".properties");
		Properties settings = new Properties();
		if (Files.exists(file)) {
			try (var reader = Files.newBufferedReader(file)) {
				settings.load(reader);
			} catch (IOException | IllegalArgumentException error) {
				LOGGER.warn("Could not read {}, so every talent is on. Is it saved as UTF-8?", file, error);
				return;
			}
		}
		List<String> lines = new ArrayList<>(List.of(
			"# Hidden Talents: set a talent to false to switch it off, then restart. On a server, the server's file counts.",
			"# Talents that are recipes aren't in here. Remove those with a data pack, like any other recipe."));
		boolean complete = true;
		for (Talent talent : Talents.ALL) {
			String value = settings.getProperty(talent.id());
			complete &= value != null;
			boolean on = value == null || !value.trim().equalsIgnoreCase("false");
			if (!on) {
				OFF.add(talent.id());
			}
			lines.add(talent.id() + "=" + on);
		}
		// Only written if talents are missing from it, so that a file someone edited stays as it is.
		if (!complete) {
			try {
				Files.createDirectories(folder);
				Files.write(file, lines);
			} catch (IOException error) {
				LOGGER.warn("Could not write {}", file, error);
			}
		}
	}
}

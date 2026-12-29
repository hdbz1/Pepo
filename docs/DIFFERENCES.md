# How Pepo differs from vanilla Minecraft

For people who run a Pepo server or play on one. This lists what you can notice. Pepo is built for Minecraft Java Edition 26.4.1.

Unless it is listed here, it should work as in vanilla 26.4.1: game rules, crafting, mobs, damage, hunger, redstone, fluids, commands, advancements, data packs, structures, terrain and biomes. These are tested against a real vanilla server.

## Differences

* **Randomness.** Mob wandering, loot, crop growth and the like follow vanilla's rules and odds, but not the same dice. A given moment will not match a vanilla server. Over time the results are the same.
* **World generation.** The same seed always gives the same world. Terrain, biomes, caves and structure positions match vanilla. Some trees, ore veins and nether fungi, and a block or two of a few structures, can sit in different spots.
* **Old worlds.** Worlds from 1.18 and later are upgraded when first opened, and the old level data is kept as a backup. Worlds from before 1.18, or from a newer version, are refused. Open an older world once in vanilla with `--forceUpgrade` first.
* **Areas explored before 1.18.** Pepo does not add the new caves and ores below y=0 to them. Vanilla only adds those to areas it loads itself, so visit them in vanilla first if you want them.
* **Player movement.** As in vanilla, the client moves the player and the server refuses moves that are too fast or go through blocks, and kicks players who hover. Bedrock players are not held to the through-blocks check. Neither vanilla nor Pepo stops a determined cheater, so use an anti-cheat plugin if you need one.
* **Force-loaded chunks.** As in vanilla, `/forceload` also keeps two rings of chunks around the area. Machines run in the first ring, but crops and other random growth only advance in the chunks you forced.
* **Chunk unloading.** A chunk can stay in memory for about 5 seconds after the last player leaves.
* **One-tick timing.** Some effects land one tick (1/20 s) earlier or later than in vanilla, such as item pickup delay or a chest lid opening. Light updates at the start of the next tick after a block change. Results and totals are the same.
* **Large explosions.** A big block of TNT going off at once can destroy a slightly different set of blocks. Vanilla is not repeatable here either.
* **Chat is unsigned by default.** No "Not Secure" marker, and chat cannot be reported. Signed chat can be turned on and needs online mode.
* **Offline-mode UUIDs** follow vanilla's rule. Offline players in a world last run on a Pepo from before November 2026 get new UUIDs, so their player data, op and whitelist entries need moving.
* **Logs** use their own wording, and IP addresses are hidden by default.
* **Packet limit.** A player who sends more than about 500 packets a second is kicked.
* **`/jfr`** records nothing, since it needs the Java runtime. Pepo adds `/tps`, `/plugins` and a few other commands.
* **`server.properties`** is not used; settings are in `pepo.toml`. `use-native-transport`, `sync-chunk-writes`, `rate-limit` and the text filtering options have no equivalent.
* **Update check.** Pepo asks GitHub at start whether a newer release is out and tells operators. Telemetry is off unless you turn it on.
* **Extras.** BungeeCord, Velocity and HAProxy forwarding, a plugin system, and Bedrock support that is still in development.

Worlds are saved in vanilla's format, so they move to and from a vanilla server as they are. A server whose `pepo.toml` says `type = "pump"` keeps Pepo's own, smaller format, and `pepo --convert-world anvil` converts it back.

## Settings

Everything is in `pepo.toml`, which Pepo writes into the server folder on first start.

* `[networking.rcon]` `enabled`: `false` by default. RCON also needs a password.
* `world.decoration_passes`: `1` by default. `2` puts trees, ores and fungi closer to vanilla's layout, for about 50% more world generation CPU and 55% more RAM.
* `world.forceload_ring`: `true` by default. `false` loads only the chunks you forced, which saves memory.
* `allow_flight`: `false` by default, as in vanilla. Hovering players are kicked after about four seconds.
* `movement_collision_check`: `true` by default. `false` turns off the check that refuses moves through blocks, in case it ever pulls honest players back.
* `tick_threads`: `0` by default, which means one per CPU thread and at most 4. More threads cost CPU and rarely make ticks faster.
* `networking.java.max_players`: `20` by default. `0` removes the limit.
* `networking.java.hide_online_players`: hides the player count and names in the server list.
* `allow_chat_reports`: `false` by default. `true` turns on signed chat and needs `online_mode = true`.
* `pause_when_empty_seconds`: the server stops ticking after this long with nobody online. `0` or less never pauses.
* `scrub_ips`: `true` by default. `false` shows full addresses in the log.
* `[update_checker]` `enabled`: `false` stops the update check.
* `[telemetry]` `enabled`: `false` by default.

## Upgrading from 0.2.10

* **World format:** new servers save in vanilla's format. A server whose config says `type = "pump"` keeps Pepo's own.
* **List files:** new `ops.json`, `whitelist.json` and ban lists are in the server folder, as in vanilla. Files already in `data/` are still used.
* **`/help`:** the numbered pages are gone, as vanilla has none.

## Upgrading from 0.2.9

The project is now named Pepo throughout, not only in the program.

* **Config:** new servers write `pepo.toml`. An existing `pumpkin.toml` is still read and left as it is.
* **Command:** `/pumpkin` is now `/pepo`, and its permission is `pumpkin:command.pepo`.
* **Plugins:** WebAssembly plugins and the plugin API keep their `pumpkin` names and work unchanged. A native plugin that depends on server crates needs `package = "pepo-..."` for those in its `Cargo.toml`.

## Upgrading from 0.2.8 or earlier

Some things are stricter than before. If your server stops at start or a player cannot join after updating, look here.

* **Config:** a `pepo.toml` that cannot be read, or has a value of the wrong type, stops the start instead of falling back to defaults.
* **BungeeCord:** needs a `secret` (BungeeGuard) or a `trusted_proxies` list. The HAProxy protocol is only accepted from `trusted_proxies` (the local machine by default).
* **Linked folders:** a world that contains symbolic links is refused unless the link targets are listed in `allowed_symlinks.txt` in the server folder.
* **Damaged data:** chunks that cannot be read are moved to a `corrupted` folder. A player whose data cannot be read, with no backup, cannot join until the file is fixed or removed.
* **Names:** Java player names must be plain ASCII.
* **Plugins:** native plugins are off unless you set `allow_native = true` under `[plugins]`. Each plugin call is limited to `max_call_time_ms` (10 seconds), and plugins ask for `server.*` permissions for server-wide actions. Native plugins must be rebuilt for plugin API 7.
* **Bedrock:** LAN discovery is off. Turn on `lan_discovery` under `[networking.bedrock.nethernet]` if you want your server listed on the local network.
* **Connection limits:** new limits on unfinished logins and connection rate per address, under `[networking.java.connection_limiter]`.
* **Management server:** starts only with a 40-character secret of letters and digits.

## Reporting a difference

If something behaves differently from vanilla and is not on this page, open an issue on the [issue tracker](https://github.com/hdbz1/Pepo/issues). Say what you did, what vanilla does and what Pepo did. A world seed and the version number help.

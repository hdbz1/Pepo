# Pepo

Pepo is a Minecraft Java Edition server written in Rust. It is a fork of [Pumpkin](https://github.com/Pumpkin-MC/Pumpkin).

How it differs from Pumpkin:

- It behaves much more like vanilla. In the tests below, Pepo gave the same result as the vanilla server in 98% of scenarios and Pumpkin in 38%.
- It is tested against the real vanilla server: the same scenario runs on both and the results are compared. Known differences are listed in [docs/DIFFERENCES.md](docs/DIFFERENCES.md).
- It has some vanilla server rules Pumpkin does not: the checks on player movement, the tick watchdog and optional signed chat.
- It opens worlds from Minecraft 1.18 and later.
- It has connection limits, and tells operators when a security fix is out.

Pumpkin is ahead in other places. It has newer work on several mobs (warden, piglins, creaking and others), on Bedrock and on the plugin API that Pepo does not have yet.

## Closeness to vanilla, against Pumpkin

Each scenario sets something up on a running server (a mob, a redstone circuit, a player clicking in a furnace), steps the game tick by tick and records what happens. A scenario counts as matching when the server's record is the same as the one from the vanilla 26.4.1 server.

| Scenarios that match vanilla | Number | Pepo | Pumpkin |
| --- | --- | --- | --- |
| Mobs and other entities | 581 | 565 (97%) | 321 (55%) |
| Blocks, redstone and world | 273 | 266 (97%) | 85 (31%) |
| Players, commands and connection | 202 | 200 (99%) | 44 (22%) |
| Combat and enchantments | 146 | 143 (98%) | 36 (25%) |
| Items, inventories and crafting | 121 | 120 (99%) | 18 (15%) |
| Other | 57 | 57 (100%) | 22 (39%) |
| All | 1,380 | 1,351 (98%) | 526 (38%) |

Read this with some care. The scenarios were written while building Pepo, so they cover what Pepo was built to get right. Pumpkin was its master branch at commit `ea4e950b4` (1 January 2027), run through the same test program. Pepo normally seeds its random numbers to follow vanilla's during tests; that was switched off here because Pumpkin has no such switch, and most of Pepo's 29 misses are scenarios that depend on dice. Only tests on a running server are counted. World generation, loot tables and recipes are tested in Pepo but were not run on Pumpkin.

## Speed and memory against vanilla

Pepo 0.2.14 and the vanilla 26.4.1 server on the same PC (Ryzen 7 7700X, Linux). Vanilla ran on Java 25 with a 1.5 GB heap and G1.

| | Vanilla | Pepo |
|---|---|---|
| Memory, empty server | 981 MB | 106 MB |
| Memory, 20 players | 1,283 MB | 292 MB |
| Memory, 100 players | 1,330 MB | 464 MB |
| Start-up | 4.4 s | 0.1 s |
| New overworld chunks per second | 90 | 225 |
| New nether chunks per second | 239 | 450 |
| New end chunks per second | 409 | 450 |
| Tick time, 20 players | 1.20 ms | 0.99 ms |
| Tick time, 100 players | 2.60 ms | 1.77 ms |
| CPU cores used, 20 players | 0.20 | 0.07 |
| CPU cores used, 100 players | 0.24 | 0.18 |
| Tick time, 500 zombies (AI off) and 500 dropped items | 2.38 ms | 1.78 ms |
| Tick time, 300 hopper chains and 100 furnaces | 1.73 ms | 1.44 ms |
| Tick time, 150 redstone clocks | 1.81 ms | 1.81 ms |
| `save-all` | 0.41 s | 0.14 s |
| Size on disk | 41 MB jar, plus Java | 198 MB |

The players were bots that stand still, so this is the cost of having them online and not of what real players do. It is one PC and one run. The scripts are in [tools/parity](tools/parity) (`l2_perf` and `l3_perf`) if you want to measure your own.

## Status

- Built for Minecraft 26.4.1.
- Clients on 1.21.11, 26.1, 26.2, 26.3 and 26.4 can join too. The older ones are less tested.
- Bedrock support is in development and has not been tested with real clients yet.
- The project is young. Back up your world before you open it in Pepo.

## Install

Linux and macOS, in a terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/hdbz1/Pepo/main/install.sh | sh
```

Windows, in PowerShell:

```powershell
irm https://raw.githubusercontent.com/hdbz1/Pepo/main/install.ps1 | iex
```

This downloads the newest release and puts the `pepo` program in `~/.local/bin` (Windows: `%LOCALAPPDATA%\Pepo`). It needs no admin rights and writes nothing else.

There are builds for:

- Linux, x86_64 and arm64 (needs glibc 2.35 or newer: Ubuntu 22.04, Debian 12, Fedora 36 or later)
- macOS on Apple silicon
- Windows 10 and 11, 64-bit

For anything else, [build it from source](#building-from-source).

To put it somewhere else, or to pick a release:

```bash
curl -fsSL https://raw.githubusercontent.com/hdbz1/Pepo/main/install.sh | sh -s -- --dir /opt/pepo --version v0.2.14
```

On Windows, set `$env:PEPO_INSTALL_DIR` or `$env:PEPO_VERSION` before running the command.

If you'd rather not run a script, download the file for your system from the [releases page](https://github.com/hdbz1/Pepo/releases/latest), unpack it, and use the `pepo` program inside.

## Update

Run the install command again. If there is a newer release it replaces the program, otherwise it does nothing.

You can update while a server is running. The running server keeps the old version until you restart it. Your worlds and settings are not touched.

To update automatically, save a copy of the install script, read it, and run that copy on a schedule:

```bash
curl -fsSL https://raw.githubusercontent.com/hdbz1/Pepo/main/install.sh -o /opt/pepo/install.sh
```

Then this line in `crontab -e` checks every night at 4:00:

```bash
0 4 * * * sh /opt/pepo/install.sh --dir /opt/pepo
```

Use the folder you installed to. The saved script never changes on its own, and it refuses a download that does not match the release's checksums. The new version is used the next time the server starts.

Pepo also tells operators when they join if a newer release is out.

### Security releases

Releases that fix a security problem are marked. A running server checks for them at start and every six hours. When one is out it prints a `SECURITY UPDATE` line in the console and tells operators in red. Update and restart when you see that. Other releases can wait.

## Start a server

Make a folder for the server and start Pepo in it. Settings and the world are kept in the folder you start it from.

```bash
mkdir ~/my-server && cd ~/my-server
pepo
```

If your terminal says `pepo` isn't found, `~/.local/bin` isn't on your `PATH`. Use the full path (`~/.local/bin/pepo`) or add that folder to your `PATH`. On Windows, start it with `& "$env:LOCALAPPDATA\Pepo\pepo.exe"`.

Connect in Minecraft to `localhost` (port 25565). Type `stop` in the console to shut down.

To remove Pepo, delete the `pepo` program and the `.pepo-version` file next to it. Your server folders stay as they are.

## Building from source

You need [Rust](https://rustup.rs) installed.

```bash
git clone https://github.com/hdbz1/Pepo.git
cd Pepo
cargo build --release
```

The program is then at `target/release/pepo`.

## Settings

On first start Pepo writes `pepo.toml` next to the world. Edit it and restart. Most of what people change is in the `[networking.java]` section:

- `address`: the address and port to listen on (default `0.0.0.0:25565`)
- `motd`: the text in the server list
- `max_players`, `view_distance`, `simulation_distance`
- `online_mode`: set to `false` for offline or LAN play

The world seed and default game mode are at the top of the file.

`ops.json`, `whitelist.json` and the ban lists are in the server folder, as in vanilla.

## How it differs from vanilla

Most things behave the same. The main differences:

- The same seed gives the same terrain, biomes and structures, but some trees and ore veins land in slightly different spots.
- Random events follow vanilla's odds but not its exact dice, so a mob will not wander the same way as on a vanilla server.
- Worlds from Minecraft 1.18 or newer are upgraded when you open them. Older worlds are refused; open them in vanilla first.

The full list, with the settings that go with it, is in [docs/DIFFERENCES.md](docs/DIFFERENCES.md).

## Tests

`tools/parity/` runs the same scenarios on a real vanilla server and on Pepo and compares the results. See [tools/parity/README.md](tools/parity/README.md).

## License

GPL-3.0, the same as Pumpkin. See [LICENSE](LICENSE).

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.

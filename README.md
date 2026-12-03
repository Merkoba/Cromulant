# Cromulant

<img src="cromulant/img/status.jpg" width="200" alt="Cromulant ant portrait">

**An ambient desktop toy that streams a live, randomly generated status feed from a colony of ants — built with Python and PySide6.**

Cromulant requires minimal interaction and runs on its own, making it a fun companion window to leave open in a tiled window manager pane. Watch your ants muse, travel the world, rack up triumphs and hits, merge into new hybrids, and compete for the top spot.

[Screenshots](screenshots.md) · [Command-Line Arguments](arguments.md) · [Artwork, Assets & Soundtrack](more.md)

---

## Highlights

- **Autonomous Ant Colony** — Start with `25` to `250` ants (`100` by default) drawn from a built-in pool of `1,000` names, a custom JSON name list, or procedurally generated names (`--no-names`).
- **Live Status Feed** — At regular intervals (`Fast`: 5s, `Normal`: 1 min, `Slow`: 5 min, or `Paused`), an ant posts a new update:
  - **Words** — Randomly generated sentences
  - **Think** — Pondering another ant's name, 3 random emojis, or a random noun
  - **Travel** — Visiting one of `248` countries
  - **Score** — Scoring a **Triumph** (`😀`, yellow border) or taking a **Hit** (`🎃`, red border)
  - **Merge** — Combining two ants' names, triumphs, and hits into a new ant while hatching a fresh replacement
- **Top Ant Leaderboard** — The footer displays the colony size and the current Top Ant, whose updates appear with a special portrait.
- **Interactive Controls & Filtering** — Terminate or merge ants directly from their portraits, toggle individual event types in the menu, and live-filter the feed by ant name or message text.
- **Video Simulation Mode** — Run fast headless or windowed multi-tick simulations and export them directly to `.mp4` with `--simulate` (requires `ffmpeg`).
- **Built-in Soundtrack** — Right-click any ant portrait to toggle *March of the Cyber Ants*.

---

## Controls & Interactions

Everything runs automatically, but you can nudge the colony at any time:

| Target | Action | Effect |
| :--- | :--- | :--- |
| **Ant Portrait** | Left-click | Terminate that ant and hatch a replacement |
| **Ant Portrait** | Middle-click | Merge that ant with another random ant |
| **Ant Portrait** | Right-click | Play / stop *March of the Cyber Ants* |
| **Menu** button | Left-click | Open main menu (Update, Restart, event toggles, Verbose, About, Close) |
| **Menu** button | Middle-click | Force an immediate update |
| **Speed** selector | Left-click | Choose `Fast`, `Normal`, `Slow`, or `Paused` |
| **Speed** selector | Middle-click | Toggle between `Slow` and `Paused` |
| **Top** button | Left-click | Scroll to the top of the feed |
| **Filter** box | Type / `Escape` | Live-filter feed entries / clear filter |
| **Footer** bar | Left-click | Toggle scroll between top and bottom |
| **Footer** bar | Middle-click | Toggle filter for the current Top Ant |
| **Window** | `Enter` | Toggle scroll between top and bottom |

Use **Menu → Restart** at any time to pick a new population size (`25`, `50`, `100`, or `250`) and reset all triumphs, hits, and ants back to zero.

---

## Installation

### With Nix Flakes

Run directly without installing:

```sh
nix run github:madprops/cromulant
```

Install into your profile:

```sh
nix profile install github:madprops/cromulant
```

Or enter the development shell / launch directly from a local clone (includes Python, PySide6, `ruff`, `mypy`, and `pyright`):

```sh
git clone https://github.com/madprops/cromulant.git
cd cromulant
./run_nix.sh
```

### Quick Installation (`pipx` on Linux)

First make sure Qt6 is installed on your system:

- **Arch Linux:** `sudo pacman -S qt6-base`
- **Ubuntu / Debian:** `sudo apt install qt6-base-dev`

Then install with `pipx`:

```sh
pipx install git+https://github.com/madprops/cromulant --force
```

### From Source (Virtual Environment)

```sh
git clone https://github.com/madprops/cromulant.git
cd cromulant
python -m venv venv
venv/bin/pip install -r requirements.txt
./run.sh
```

You can also launch directly with `venv/bin/python -m cromulant.main`.

---

## Command-Line Usage

Cromulant supports extensive CLI flags for window layout, typography, event weights, custom datasets, multiple save states, and video capture. See [arguments.md](arguments.md) for the complete reference.

Examples:

```sh
# Start a fresh 50-ant colony in a custom save file with made-up names
cromulant --ants ~/colonies/lab.json --clean --population 50 --no-names

# Run a second independent instance side-by-side
cromulant --program cromulant-2 --title "Colony 2" --ants ~/colonies/second.json

# Minimal frameless tiled pane with monospace font
cromulant --no-header --no-footer --no-intro --mono --speed fast

# Record a 120-tick simulation to ./videos/demo.mp4 (requires ffmpeg)
cromulant --simulate 120 --sim-delay 0.5 --sim-name demo
```

---

## Algorithm <a name="algorithm"></a>

1. **Ant Selection** — On each tick, an ant is picked via weighted random selection where ants that haven't updated recently carry more weight (proportional to time since their last update).
2. **Action Selection** — An enabled event method is chosen using configurable weights (defaults: `words = 4`, `triumph = 2`, `hit = 2`, `travel = 2`, `think = 2`, `merge = 1`). Some methods perform an additional weighted roll—for example, `think` picks between another ant's name, 3 random emojis, or a random noun.
3. **Merging** — A merge counter charges up by 1 on each tick until it reaches `10` (or immediately if Merge is the only enabled action). When a merge triggers:
   - Two ants' names are split into words (filtering out connectors like `of`, `de`, `da`, `the`) and padded with random words if either side has fewer than 2 words.
   - A unique two-word combination is selected from the two sets.
   - The merged ant inherits the combined triumphs and hits of both parents.
   - Both original ants are terminated, the merged ant hatches, and an extra random ant hatches to keep the population constant.
4. **Top Ant Scoring** — Recalculated on every change. Raw score is `triumph - hits`, weighted by a logarithmic factor so ants with more triumphs outrank ants with the same net balance:

   $$\text{weighted\_score} = (\text{triumph} - \text{hits}) \times \bigl(1 + \ln(\text{triumph} + 1)\bigr)$$

   Ties break by higher raw score, then by oldest creation time.

---

## Storage

By default, state and preferences are saved under standard platform directories:

- **Ants state:** `~/.local/share/cromulant/ants.json` (override with `--ants <path>`)
- **Settings:** `~/.config/cromulant/settings.json`

Use `--ants <path>` to maintain multiple separate colonies, and `--names <path>` to supply a custom JSON array of names (any remaining ants beyond the list are created with generated names). Combine `--program <id>` with `--ants <path>` to run multiple instances simultaneously.

---

## The Name

I read the word [cromulent](https://www.merriam-webster.com/wordplay/what-does-cromulent-mean) being used somewhere, which turned out to have been invented by *The Simpsons*.

I started a new programming project to practice and study, tried to name it after that word, and made a typo. I liked the typo and built a game around it.

---

## License

Cromulant is **dual-licensed**:

### 1. Open Source — GNU GPLv3

Cromulant is free and open-source software licensed under the **GNU General Public License v3.0** ([LICENSE](LICENSE)).

You are free to use, study, modify, and redistribute it. If you distribute a modified version or a derivative work, you **must** license it under the GPL-3.0 and make the complete corresponding source code available.

### 2. Commercial License

If you wish to use, integrate, or distribute Cromulant in a closed-source, proprietary, or commercial product without the copyleft obligations of GPL-3.0, a **commercial license** is available.

For commercial licensing inquiries, contact **Merkoba** at [merkoba.com](https://merkoba.com) or via [GitHub](https://github.com/madprops/cromulant).

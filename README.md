# Cyb3R-Raz3
• A fast-paced neon arcade maze runner built with Python &amp; Pygame featuring procedural DFS mazes, 3-star progression, and eclipse fog mechanics.


# Cyb3R Raz3

**Cyb3R Raz3** is a fast-paced, synthwave-styled arcade maze runner built in Python and Pygame. Race through procedurally generated neon labyrinths, beat target move and time limits to earn 3-star ratings, and unlock atmospheric new worlds.

---

## Worlds & Features

* **World 01 — FRACTUR3D MATRIX:** Navigate high-contrast neon purple and teal cyber-labyrinths across 10 escalating levels.
* **World 02 — BEYOND THE ECLIPSE:** Unlocked at **75% completion (23/30 stars)** in World 1. Features a crimson/solar palette, wall-blocked corridor line-of-sight, and dense eclipse cloud blankets in the final stages.
* **3-Star Rating & Progression System:** Earn up to 3 stars per level based on total moves and completion time, tracked automatically across sessions.
* **Fluid Arcade Controls:** Delta-time (`dt`) normalized movement, animated directional fire trail, and 24-pixel corner-snapping assist for smooth high-speed turns.
* **Procedural Maze Generation:** Every stage uses randomized Depth-First Search (DFS) carving with configurable extra passages so no two runs feel identical.

---

## Controls

| Key | Action |
| :--- | :--- |
| **Arrow Keys** / **WASD** | Move Player Cube |
| **R** | Instant Quick-Restart Current Level |
| **ESC** | Quit Game |
| **Left / Right Arrows** | Browse Worlds Carousel |

---

## Play on Windows (No Python Required)

1. Go to the **[Releases](../../releases)** section on the right sidebar.
2. Download **`Cyb3R_Raz3_v0.2.zip`** and extract the folder.
3. Double-click **`Cyb3R_Raz3.exe`** to launch in fullscreen.

---

## Run from Source

1. Make sure **Python 3.10+** is installed, then install dependencies:
   ```bash
   pip install pygame pygame-menu
   ```
2. Run the main entry point:
   ```bash
   python "MAIN MODULE.py"
   ```

---

## Project Structure

* `MAIN MODULE.py` — Core game loop, state machine, and delta-time frame controller
* `SETTINGS.py` — Centralized tuning for palettes, level star targets, player physics, and eclipse fog
* `MAZE_GENERATOR.py` — Procedural DFS maze generator
* `ENTITIES.py` — Player movement with corner-snapping assist, walls, and animated trail
* `DRAW.py` — Worlds carousel, 5×2 level select grid, star renderer, and wall-blocked fog masks
* `MENU.py` — Main menu, level cleared, and world cleared UI overlays
* `RECORDS.py` — JSON/text persistence for best moves, best times, unlocked levels, and stars

---

## Assets & Credits

* **Typography (`audiowide-UI.ttf`):** *Audiowide* font designed by Brian J. Bonislawsky (Astigmatic) via Google Fonts.
* **Background Music (`BG.mp3`):** Synthwave/electronic background soundtrack sourced from free community audio libraries.
* **Player Cube & Flame Trail (`cube.png`, `fire_bolt.png`):** Custom-edited pixel/arcade sprites with procedural frame-by-frame trail slicing.
* **Eclipse Fog (`fog.png`):** Custom-processed pixel/mist sprite sheet with alpha-thresholding and dynamic corridor masking.
* **UI Icons (`STAR.png`, `LOCK.jpg`):** Custom-rendered vector star polygons and community UI icons.

---

## License

The source code in this repository is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details. Third-party fonts, audio, and sprite assets retain their respective original licenses.

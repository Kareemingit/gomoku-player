# Intelligent Gomoku Player (AI310 / CS361)

**Capital University (formerly Helwan University) — Faculty of Computing & Artificial Intelligence**  
**Course Project:** Artificial Intelligence (AI310 / CS361) — Fall Semester 1 (2026–2027)

An intelligent, modular **Gomoku (Five in a Row)** player built in Python using classical adversarial search (**Pure Minimax** and **Minimax with Alpha-Beta Pruning**), **Dual Heuristic Evaluation Functions (H1 & H2)**, localized candidate-move pruning, heuristic move ordering, and **Adaptive Difficulty Scaling**.

The engine follows a clean **5-Layer Architecture**, allowing the exact same AI core to power three unified interfaces:
- **Tkinter Desktop GUI** *(Default — zero third-party dependencies)*
- **FastAPI + Web GUI** *(Browser-based with 10 REST API endpoints)*
- **Terminal CLI** *(Lightweight console interface)*

---

## Key Features

- **Configurable Board Sizes:** Supports any $n \times n$ board from `5×5` up to `19×19` (default: standard `15×15`).
- **Standard Exact-5 Overline Rule:** Enforces official Standard Gomoku rules (6+ consecutive stones do not win) with a live toggle for Freestyle (`5+`), plus early draw detection.
- **Four Official AI Engine Modes:**
  1. `Pure Minimax + Heuristic 1` (5-Cell Sliding Window)
  2. `Minimax + Alpha-Beta + Heuristic 1`
  3. `Pure Minimax + Heuristic 2` (Open/Closed Contiguous Patterns)
  4. `Minimax + Alpha-Beta + Heuristic 2`
- **Adaptive Difficulty Mode:** Dynamically scales search depth and heuristic complexity (`Easy`, `Medium`, `Hard`) based on real-time human tactical pressure.
- **Live Mid-Game Reconfiguration & Undo:** Switch algorithms, heuristics, difficulty, or search depth (`1–5`) mid-game without restarting, or undo the last full turn.
- **Real-Time AI Telemetry:** Displays active algorithm, heuristic, effective depth, thinking time, nodes explored, Alpha-Beta cutoffs, best move score, board evaluation ($B - W$), and full move history.

---

## Project Structure

```text
gomoku-player-main/
├── main.py                      # Main launcher (Tkinter default, --web, --cli)
├── requirements.txt             # Optional dependencies (FastAPI, Uvicorn, Matplotlib)
├── README.md                    # Project documentation
├── src/
│   ├── game/
│   │   ├── Constants.py         # Shared constants (EMPTY, BLACK, WHITE, limits)
│   │   ├── BoardLine.py         # Precomputed directional line dataclass
│   │   ├── Board.py             # Board matrix, move/undo, win/overline & early draw
│   │   └── GameCoordinator.py   # Match lifecycle, history, undo & live AI updates
│   ├── player/
│   │   ├── AI_Coordinator.py    # Difficulty presets, Adaptive scaling & telemetry
│   │   ├── Minimax.py           # Minimax, Alpha-Beta, candidate pruning & move ordering
│   │   ├── Heuristic.py         # Heuristic 1: 5-Cell Sliding Window (exponential weights)
│   │   └── Heuristic2.py        # Heuristic 2: Open/Closed Contiguous Pattern Recognition
│   ├── api/
│   │   ├── server.py            # FastAPI REST server (10 endpoints)
│   │   └── schemas.py           # Pydantic request/response validation models
│   └── ui/
│       ├── TkinterUI.py         # Classic wooden Tkinter Desktop GUI (Default)
│       ├── TerminalUI.py        # Interactive console CLI
│       └── web/                 # HTML5 / CSS3 / Vanilla JS browser interface
├── tests/
│   └── test_suite.py            # Automated unit tests (rules, AI equivalence & API)
└── experiments/
    ├── run_experiments.py       # 24-run search benchmark & Head-to-Head runner
    └── results/                 # Generated CSV tables and high-DPI Matplotlib plots
```

---

## Quick Start & Usage

### 1. Prerequisites
- **Python 3.10+** (Required)
- The default **Tkinter Desktop GUI** and **Terminal CLI** run using Python's standard library only.
- To run the **Web GUI (FastAPI)** or regenerate **benchmark plots**, install the optional dependencies:

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
# Launch Tkinter Desktop GUI (Default — recommended for local play & demos)
python main.py

# Launch FastAPI Server + Browser Web GUI ([http://127.0.0.1:8000](http://127.0.0.1:8000))
python main.py --web

# Launch Terminal CLI
python main.py --cli
```

### 3. Run Unit Tests & Benchmarks

```bash
# Run automated unit tests
python -m unittest discover -s tests

# Re-run all 24 search benchmarks, Head-to-Head matches & plots
python experiments/run_experiments.py
```

---

## AI Engine Overview

| Component | Implementation Details |
| :--- | :--- |
| **Search Algorithm** | Unified recursive `_minimax` supporting both **Pure Minimax** and **Minimax + Alpha-Beta Pruning** with depth-aware terminal scoring (`±(WIN_SCORE + depth)`). |
| **Candidate Pruning** | Three-tier move generator: (1) immediate winning move, (2) immediate opponent-win block, (3) empty cells within Chebyshev distance `1` of existing stones. |
| **Move Ordering** | Heuristic sorting (`_order_moves`) applied selectively when `use_alpha_beta=True` and `depth > 1` to maximize early cutoffs. |
| **Heuristic 1 (H1)** | 5-cell sliding window over all directional `BoardLine`s with exponential weights `{1: 1, 2: 10, 3: 100, 4: 1000, 5: 10000}`. Naturally detects gapped threats (`XX_X`, `XX_XX`). |
| **Heuristic 2 (H2)** | Single-pass $O(L)$ contiguous pattern recognition distinguishing open vs. closed ends (`five`, `open_four`, `closed_four`, `open_three`, `closed_three`, etc.). ~2.7× faster per node than H1. |
| **Adaptive Mode** | Evaluates human advantage via H2 before each AI move: escalates to `Hard` (`adv >= +80`), relaxes to `Easy` (`adv <= -250`), or maintains `Medium`. |

---

## Experimental Results Summary

### Controlled Search Benchmarks (Average across 3 Scenarios at Depth 3)

| Configuration | Avg Nodes | Avg Cutoffs | Node Reduction | Avg Time (ms) | Speedup vs. Minimax |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Minimax + H1** | 7,688.7 | 0.0 | 0.00% | 7,081.09 | 1.00× *(Baseline)* |
| **Alpha-Beta + H1** | 259.0 | 33.3 | **96.63%** | 587.39 | **12.06×** |
| **Minimax + H2** | 7,688.7 | 0.0 | 0.00% | 2,600.53 | 1.00× *(Baseline)* |
| **Alpha-Beta + H2** | 276.3 | 33.3 | **96.41%** | **217.69** | **11.95×** *(32.53× vs. MM+H1)* |

- **100% Decision Optimality:** Alpha-Beta Pruning matched Pure Minimax on exact Best Move and Best Score across all 12 paired test cases (peaking at **98.12%** node reduction on Defensive Threat `9×9`).
- **Head-to-Head (`9×9`, Alpha-Beta, Depth 2):** **Heuristic 1 defeated Heuristic 2 `2–0`** (27 moves as Black, 32 moves as White) because its 5-cell window detects split/gapped threats (`XX_X`, `XX_XX`), whereas Heuristic 2 runs **~2.7× faster per node** and scales more smoothly to deeper real-time search (`Depth 3–4`).

---

## REST API Endpoints (`--web` Mode)

| Method & Endpoint | Description |
| :--- | :--- |
| `GET /` | Serves the interactive Web GUI |
| `GET /api/health` | Service health check & active session count |
| `POST /api/game/new` | Creates a new game session (auto-opens if Human is White) |
| `GET /api/game/{id}` | Returns full board state, telemetry, evaluation & move history |
| `POST /api/game/{id}/move` | Validates and executes a human move |
| `POST /api/game/{id}/ai-move` | Runs Adaptive scaling (if active) + Minimax/Alpha-Beta turn |
| `POST /api/game/{id}/undo` | Reverts the last full turn |
| `POST /api/game/{id}/settings` | Updates AI algorithm, heuristic, depth, or difficulty live |
| `GET /api/game/{id}/evaluate` | Returns Black, White, and Net ($B - W$) heuristic scores |
| `DELETE /api/game/{id}` | Cleans up a finished session |

Intelligent Gomoku Player (AI310 / CS361)Capital University (formerly Helwan University) — Faculty of Computing & Artificial IntelligenceCourse Project: Artificial Intelligence (AI310 / CS361)An intelligent, modular Gomoku (Five in a Row) player built in Python using classical adversarial search (Pure Minimax and Minimax with Alpha-Beta Pruning), Dual Heuristic Evaluation Functions (H1 & H2), localized candidate-move pruning, heuristic move ordering, and Adaptive Difficulty Scaling.The engine is designed with a clean 5-Layer Architecture, allowing the exact same AI core to power three unified interfaces:Tkinter Desktop GUI (Default — zero third-party dependencies)FastAPI + Web GUI (Browser-based with 10 REST API endpoints)Terminal CLI (Lightweight console interface)Key FeaturesConfigurable Board Sizes: Supports any $n \times n$ board from 5×5 up to 19×19 (default: standard 15×15).Standard Exact-5 Overline Rule: Enforces official Standard Gomoku rules (6+ stones do not win) with a live toggle for Freestyle (5+).Four Official AI Engine Modes:Pure Minimax + Heuristic 1 (5-Cell Sliding Window)Minimax + Alpha-Beta + Heuristic 1Pure Minimax + Heuristic 2 (Open/Closed Contiguous Patterns)Minimax + Alpha-Beta + Heuristic 2Adaptive Difficulty Mode: Dynamically scales search depth and heuristic complexity (Easy, Medium, Hard) based on real-time human tactical pressure.Live Mid-Game Reconfiguration & Undo: Switch algorithms, heuristics, or search depth (1–5) mid-game without restarting, or undo the last full turn.Real-Time AI Telemetry: Displays active algorithm, heuristic, effective depth, thinking time, nodes explored, Alpha-Beta cutoffs, best move score, board evaluation ($B - W$), and full move history.Project Structuregomoku-player-main/
├── main.py                        # Main launcher (Tkinter default, --web, --cli)
├── requirements.txt               # Optional dependencies (FastAPI, Uvicorn, Matplotlib)
├── README.md                      # Project documentation
├── src/
│   ├── game/
│   │   ├── Constants.py           # Shared constants (EMPTY, BLACK, WHITE, limits)
│   │   ├── BoardLine.py           # Precomputed directional line dataclass
│   │   ├── Board.py               # Board matrix, move/undo, win/overline & early draw
│   │   └── GameCoordinator.py     # Match lifecycle, history, undo & live AI updates
│   ├── player/
│   │   ├── AI_Coordinator.py      # Difficulty presets, Adaptive scaling & telemetry
│   │   ├── Minimax.py             # Minimax, Alpha-Beta, candidate pruning & move ordering
│   │   ├── Heuristic.py           # Heuristic 1: 5-Cell Sliding Window (exponential weights)
│   │   └── Heuristic2.py          # Heuristic 2: Open/Closed Contiguous Pattern Recognition
│   ├── api/
│   │   ├── server.py              # FastAPI REST server (10 endpoints)
│   │   └── schemas.py             # Pydantic request/response validation models
│   └── ui/
│       ├── TkinterUI.py           # Classic wooden Tkinter Desktop GUI (Default)
│       ├── TerminalUI.py          # Interactive console CLI
│       └── web/                   # HTML5 / CSS3 / JS browser interface
├── tests/
│   └── test_suite.py              # Automated unit tests (rules, overline, MM vs AB, adaptive)
└── experiments/
    ├── run_experiments.py         # Reproducible 24-run benchmark & Head-to-Head script
    └── results/                   # Generated CSV tables & Matplotlib comparison plots
Installation & Quick Start1. Run Immediately (Tkinter Desktop GUI — No External Packages Needed)Requires Python 3.10+ (uses Python's built-in tkinter):python main.py
2. Optional: Install Dependencies for Web GUI & Benchmarkspip install -r requirements.txt
3. Run Other InterfacesBrowser Web GUI + FastAPI Server (opens at http://127.0.0.1:8000, Swagger docs at /docs):python main.py --web
Terminal CLI:python main.py --cli
4. Run Unit Tests & BenchmarksAutomated Unit Test Suite:python -m unittest discover -s tests
Comparative Benchmarks & Plots:python experiments/run_experiments.py
Benchmark Summary (Depth 3 Average Across 3 Scenarios)ConfigurationAvg Nodes ExploredAvg CutoffsNode ReductionAvg Time (ms)Speedup vs. MinimaxMinimax + H17,688.70.00.00%7,081.091.00× (Baseline)Alpha-Beta + H1259.033.396.63%587.3912.06×Minimax + H27,688.70.00.00%2,600.531.00× (Baseline)Alpha-Beta + H2276.333.396.41%217.6911.95× (32.53× total)100% Decision Optimality: Alpha-Beta Pruning returned the exact same move and score as Pure Minimax across all 24 controlled runs.Head-to-Head (9×9, Depth 2, Alpha-Beta): Heuristic 1 defeated Heuristic 2 (2–0) due to catching gapped/split threats (XX_X), while Heuristic 2 was 2.7× faster per evaluated node.

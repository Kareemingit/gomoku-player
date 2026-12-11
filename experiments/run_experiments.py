import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.game.Board import Board
from src.game.Constants import Black, White
from src.player.AI_Coordinator import AI_Coordinator


RESULTS_DIR = PROJECT_ROOT / "experiments" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def build_benchmark_scenarios():
    """
    Standard deterministic Gomoku test positions (15x15) used for fair
    comparison across all 4 algorithm/heuristic configurations.
    """
    return [
        {
            "name": "Opening_Center_15x15",
            "board_size": 15,
            "player_to_move": Black,
            "moves": [
                (7, 7, Black),
                (7, 8, White),
                (8, 7, Black),
                (6, 6, White),
            ],
        },
        {
            "name": "Midgame_Tactical_15x15",
            "board_size": 15,
            "player_to_move": Black,
            "moves": [
                (7, 7, Black),
                (7, 8, White),
                (8, 7, Black),
                (6, 8, White),
                (9, 7, Black),
                (10, 7, White),
                (8, 6, Black),
                (8, 8, White),
            ],
        },
        {
            "name": "Defensive_Threat_9x9",
            "board_size": 9,
            "player_to_move": White,
            "moves": [
                (4, 4, Black),
                (4, 5, White),
                (4, 3, Black),
                (3, 4, White),
                (4, 2, Black),
                (5, 5, White),
            ],
        },
    ]


def create_board_from_scenario(scenario):
    board = Board(scenario["board_size"], allow_overline=False)
    for row, col, player in scenario["moves"]:
        board.make_move(row, col, player)
    return board


def run_search_benchmarks():
    scenarios = build_benchmark_scenarios()
    depths = [2, 3]
    configs = [
        ("Minimax + H1", 1, False),
        ("Alpha-Beta + H1", 1, True),
        ("Minimax + H2", 2, False),
        ("Alpha-Beta + H2", 2, True),
    ]

    rows = []

    print("=== Running Search Benchmarks (4 Configurations) ===")
    for scenario in scenarios:
        for depth in depths:
            baseline_nodes = {}

            for label, h_num, use_ab in configs:
                board = create_board_from_scenario(scenario)
                ai = AI_Coordinator(
                    player=scenario["player_to_move"],
                    depth=depth,
                    heuristic_number=h_num,
                    use_alpha_beta=use_ab,
                    difficulty="custom",
                )

                best_node = ai.get_best_move(board)
                best_move = board._from_node(best_node) if best_node is not None else None
                stats = ai.get_statistics(board)

                if not use_ab:
                    baseline_nodes[h_num] = stats["nodes_explored"]
                    reduction_pct = 0.0
                else:
                    base = baseline_nodes.get(h_num, 0)
                    if base > 0:
                        reduction_pct = (1.0 - (stats["nodes_explored"] / base)) * 100.0
                    else:
                        reduction_pct = 0.0

                row = {
                    "Scenario": scenario["name"],
                    "Board_Size": scenario["board_size"],
                    "Depth": depth,
                    "Configuration": label,
                    "Heuristic": f"H{h_num}",
                    "Alpha_Beta": use_ab,
                    "Best_Move": str(best_move),
                    "Best_Score": stats["best_score"],
                    "Nodes_Explored": stats["nodes_explored"],
                    "AB_Cutoffs": stats["alpha_beta_cutoffs"],
                    "Node_Reduction_Pct": round(reduction_pct, 2),
                    "Thinking_Time_ms": round(stats["thinking_time"] * 1000.0, 2),
                }
                rows.append(row)

                print(
                    f"[{scenario['name']} | D={depth}] {label:<16} -> "
                    f"Move={best_move}, Nodes={stats['nodes_explored']:>5}, "
                    f"Cutoffs={stats['alpha_beta_cutoffs']:>4}, "
                    f"Reduction={reduction_pct:>5.1f}%, "
                    f"Time={row['Thinking_Time_ms']:>7.2f} ms"
                )

    csv_path = RESULTS_DIR / "search_benchmarks.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved benchmark table to: {csv_path}")
    return rows


def run_heuristic_head_to_head(board_size=9, depth=2, max_moves=60):
    """Plays H1 vs H2 (both as Black and White) using Alpha-Beta Pruning."""
    print(f"\n=== Head-to-Head: Heuristic 1 vs Heuristic 2 ({board_size}x{board_size}, Depth {depth}) ===")
    matches = [
        ("H1_Black_vs_H2_White", 1, 2),
        ("H2_Black_vs_H1_White", 2, 1),
    ]

    match_rows = []

    for match_name, black_h, white_h in matches:
        board = Board(board_size, allow_overline=False)
        ai_black = AI_Coordinator(Black, depth=depth, heuristic_number=black_h, use_alpha_beta=True)
        ai_white = AI_Coordinator(White, depth=depth, heuristic_number=white_h, use_alpha_beta=True)

        current_player = Black
        winner = "Draw"
        moves_played = 0
        total_nodes = {Black: 0, White: 0}
        total_time = {Black: 0.0, White: 0.0}

        for _ in range(max_moves):
            ai = ai_black if current_player == Black else ai_white
            move_node = ai.get_best_move(board)
            if move_node is None:
                break

            stats = ai.get_statistics(board)
            total_nodes[current_player] += stats["nodes_explored"]
            total_time[current_player] += stats["thinking_time"]

            row, col = board._from_node(move_node)
            board.make_move(row, col, current_player)
            moves_played += 1

            if board.check_win(row, col, current_player):
                winner = f"H{black_h} (Black)" if current_player == Black else f"H{white_h} (White)"
                break

            if board.is_full():
                break

            current_player = White if current_player == Black else Black

        result_row = {
            "Match": match_name,
            "Board_Size": board_size,
            "Depth": depth,
            "Winner": winner,
            "Moves_Played": moves_played,
            "Black_Total_Nodes": total_nodes[Black],
            "White_Total_Nodes": total_nodes[White],
            "Black_Time_s": round(total_time[Black], 3),
            "White_Time_s": round(total_time[White], 3),
        }
        match_rows.append(result_row)
        print(
            f"{match_name:<22} -> Winner: {winner:<14} | Moves: {moves_played:>2} | "
            f"Black Time: {result_row['Black_Time_s']}s | White Time: {result_row['White_Time_s']}s"
        )

    csv_path = RESULTS_DIR / "heuristic_head_to_head.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(match_rows[0].keys()))
        writer.writeheader()
        writer.writerows(match_rows)

    print(f"Saved head-to-head table to: {csv_path}")
    return match_rows


def save_charts(benchmark_rows):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nNote: Install matplotlib (pip install matplotlib) to generate PNG charts for the report.")
        return

    # Aggregate average nodes and thinking time by Configuration at Depth 3
    depth_target = 3
    filtered = [r for r in benchmark_rows if r["Depth"] == depth_target]
    configs = ["Minimax + H1", "Alpha-Beta + H1", "Minimax + H2", "Alpha-Beta + H2"]

    avg_nodes = []
    avg_time = []
    for cfg in configs:
        cfg_rows = [r for r in filtered if r["Configuration"] == cfg]
        avg_nodes.append(sum(r["Nodes_Explored"] for r in cfg_rows) / len(cfg_rows))
        avg_time.append(sum(r["Thinking_Time_ms"] for r in cfg_rows) / len(cfg_rows))

    colors = ["#ef4444", "#22c55e", "#f97316", "#38bdf8"]

    # Chart 1: Average Nodes Explored
    plt.figure(figsize=(8, 4.8))
    bars = plt.bar(configs, avg_nodes, color=colors)
    plt.title(f"Average Nodes Explored (Depth {depth_target}) — Minimax vs Alpha-Beta")
    plt.ylabel("Nodes Explored")
    for bar, val in zip(bars, avg_nodes):
        plt.text(bar.get_x() + bar.get_width() / 2, val, f"{val:,.0f}", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    chart1 = RESULTS_DIR / "nodes_comparison_depth3.png"
    plt.savefig(chart1, dpi=150)
    plt.close()

    # Chart 2: Average Thinking Time
    plt.figure(figsize=(8, 4.8))
    bars = plt.bar(configs, avg_time, color=colors)
    plt.title(f"Average Thinking Time in ms (Depth {depth_target}) — Minimax vs Alpha-Beta")
    plt.ylabel("Time (ms)")
    for bar, val in zip(bars, avg_time):
        plt.text(bar.get_x() + bar.get_width() / 2, val, f"{val:,.1f} ms", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    chart2 = RESULTS_DIR / "time_comparison_depth3.png"
    plt.savefig(chart2, dpi=150)
    plt.close()

    print(f"Saved report charts to:\n  - {chart1}\n  - {chart2}")


if __name__ == "__main__":
    benchmark_rows = run_search_benchmarks()
    run_heuristic_head_to_head()
    save_charts(benchmark_rows)
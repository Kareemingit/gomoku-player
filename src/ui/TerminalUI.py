from src.game.Constants import (
    Black,
    White,
    MIN_BOARD_SIZE,
    MAX_BOARD_SIZE,
    MAX_SEARCH_DEPTH,
    DIFFICULTY_LEVELS,
)
from src.game.GameCoordinator import GameCoordinator


class TerminalUI:

    def __init__(self, game):
        self.game = game

    def display_board(self):
        board_state = self.game.get_board_state()
        size = len(board_state)

        print("\n")
        print("     ", end="")

        for col in range(size):
            print(f"{col:^4}", end="")

        print("\n")

        for row in range(size):
            print(f"{row:3} ", end="")

            for col in range(size):
                cell = board_state[row][col]
                if cell == Black:
                    symbol = "B"
                elif cell == White:
                    symbol = "W"
                else:
                    symbol = "."
                print(f"{symbol:^4}", end="")

            print()

    def get_human_move(self):
        while True:
            try:
                row = int(input("\nEnter row: "))
                col = int(input("Enter column: "))
                return row, col
            except ValueError:
                print("Please enter valid integers.")

    def display_evaluation(self):
        evaluation = self.game.get_board_evaluation()

        print("\n--- Board Evaluation ---")
        print(f"Black score: {evaluation['black_score']}")
        print(f"White score: {evaluation['white_score']}")
        print(f"Final evaluation: {evaluation['evaluation']}")

    def display_ai_statistics(self):
        stats = self.game.get_ai_statistics()

        print("\n--- AI Thinking Information ---")
        print(
            f"Algorithm: {'Minimax + Alpha-Beta' if stats['use_alpha_beta'] else 'Pure Minimax'}"
        )
        print(f"Heuristic: {stats['heuristic_name']}")
        print(f"Difficulty / Level: {stats['difficulty']} ({stats['adaptive_level']})")
        print(f"Strategy note: {stats['adaptive_reason']}")

        print("\nTop Candidate Moves:")
        for candidate in stats["candidate_scores"][:8]:
            print(f"  Move {tuple(candidate['move'])}: Score = {candidate['score']}")

        print(f"\nBest score: {stats['best_score']}")
        print(f"Search depth: {stats['depth']}")
        print(f"Nodes explored: {stats['nodes_explored']}")
        print(f"Alpha-beta cutoffs: {stats['alpha_beta_cutoffs']}")
        print(f"Thinking time: {stats['thinking_time']:.4f} seconds")

    def play_game(self):
        self.display_board()

        while True:
            status = self.game.get_game_status()

            if status["game_over"]:
                break

            if status["current_player"] == status["human_player"]:
                print("\nYour turn!")
                row, col = self.get_human_move()
                result = self.game.play_human_turn(row, col)

                if result == "invalid":
                    print("Invalid move! Try again.")
                    continue

                self.display_board()
                self.display_evaluation()
            else:
                print("\nAI is thinking...")
                move, result = self.game.play_ai_turn()

                if move is not None:
                    print(f"\nAI played: {move}")
                    self.display_board()
                    self.display_ai_statistics()
                    self.display_evaluation()

            if result == "no_move_found":
                print("ERROR: AI couldn't find a valid move.")
                return

            if result in ("win", "draw"):
                break

        status = self.game.get_game_status()
        print("\n========= GAME OVER ==========")

        if status["winner"] is None:
            print("It's a draw!")
        elif status["winner"] == status["human_player"]:
            print("Congratulations! You won!")
        else:
            print("AI wins!")


def main():
    while True:
        try:
            board_size = int(
                input(f"Enter board size ({MIN_BOARD_SIZE}-{MAX_BOARD_SIZE}, default 15): ")
                or "15"
            )
            if MIN_BOARD_SIZE <= board_size <= MAX_BOARD_SIZE:
                break
            print(f"Board size must be between {MIN_BOARD_SIZE} and {MAX_BOARD_SIZE}.")
        except ValueError:
            print("Please enter a valid integer.")

    while True:
        difficulty = (
            input(f"Choose difficulty {DIFFICULTY_LEVELS} (default custom): ")
            .strip()
            .lower()
            or "custom"
        )
        if difficulty in DIFFICULTY_LEVELS:
            break
        print(f"Please choose one of {DIFFICULTY_LEVELS}.")

    depth = 2
    heuristic_number = 2
    if difficulty == "custom":
        while True:
            try:
                depth = int(
                    input(f"Enter AI search depth (1-{MAX_SEARCH_DEPTH}, default 2): ")
                    or "2"
                )
                if 1 <= depth <= MAX_SEARCH_DEPTH:
                    break
                print(f"Depth must be between 1 and {MAX_SEARCH_DEPTH}.")
            except ValueError:
                print("Please enter a valid integer.")

        while True:
            try:
                heuristic_number = int(input("Choose heuristic (1 or 2, default 2): ") or "2")
                if heuristic_number in (1, 2):
                    break
                print("Please choose 1 or 2.")
            except ValueError:
                print("Please enter a valid integer.")

    ab_choice = (
        input("Use Alpha-Beta Pruning? (Y/n, default Y): ").strip().lower() or "y"
    )
    use_alpha_beta = ab_choice != "n"

    overline_choice = (
        input("Allow overline (6+ stones win)? (y/N, default N): ").strip().lower()
        or "n"
    )
    allow_overline = overline_choice == "y"

    while True:
        choice = (input("Choose your color (B/W, default B): ").strip().upper() or "B")
        if choice == "B":
            human_player = Black
            break
        elif choice == "W":
            human_player = White
            break
        print("Please choose B or W.")

    game = GameCoordinator(
        board_size=board_size,
        depth=depth,
        human_player=human_player,
        heuristic_number=heuristic_number,
        use_alpha_beta=use_alpha_beta,
        allow_overline=allow_overline,
        difficulty=difficulty,
    )

    terminal = TerminalUI(game)
    terminal.play_game()


if __name__ == "__main__":
    main()
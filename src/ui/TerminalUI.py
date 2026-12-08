from Constants import Black, White, MIN_BOARD_SIZE, MAX_BOARD_SIZE
from GameCoordinator import GameCoordinator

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
                print("Please enter vaild integers.")

    def display_evaluation(self):

        evalation = self.game.get_board_evaluation()

        print("\n--- Board Evaluation ---")
        print(f"Black score: {evalation['black_score']}")
        print(f"White score: {evalation['white_score']}")
        print(f"Final evaluation: {evalation['evaluation']}")


    def display_ai_statistics(self):

        stats = self.game.get_ai_statistics()

        print("\n--- AI Thinking Information ---")

        print("\nCandidate moves:")

        for move, score in stats["candidate_scores"]:
            print(f"Move {move}: Score = {score}")

        print(f"\nBest score: {stats['best_score']}")
        print(f"Search depth: {stats['depth']}")
        print(f"Nodes explored: {stats['nodes_explored']}")
        print(f"Alpha-beta cutoffs: {stats['alpha_beta_cutoffs']}")
        print(f"Thinking time {stats['thinking_time']:.4f} seconds")

    def play_game(self):

        self.display_board()

        while True:

            status = self.game.get_game_status()

            if status["game_over"]:
                break
            if status["current_player"] == status["human_player"]:

                print("\nYour turn!")

                row, col = self.get_human_move()

                result = self.game.play_human_turn(row,col)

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

            if result == "win":
                break

            if result == "draw":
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
            board_size = int(input("Enter board size (5-18): "))

            if MIN_BOARD_SIZE <= board_size <= MAX_BOARD_SIZE:
                break

            print("Board size must between 5 and 18.")

        except ValueError:
            print("Please enter a valid integer.")

    while True:
        try:
            depth = int(input("Enter AI search depth: "))

            if depth >= 1:
                break

            print("Depth must be at least 1.")

        except ValueError:
            print("Please enter a valid integer.")

    while True:

        choice = input("Choose your color (B/W): ").upper()

        if choice == "B":
            human_player = Black
            break

        elif choice == "W":
            human_player = White
            break

        print("Please choose B or W.")

    game = GameCoordinator(board_size, depth, human_player)

    terminal = TerminalUI(game)

    terminal.play_game()

if __name__ == "__main__":
    main()
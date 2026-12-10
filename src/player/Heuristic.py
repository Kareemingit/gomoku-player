from src.game.Constants import Black, White, SCORE, WIN_LENGTH

class Heuristic:

    def __init__(self):
        self.black_score = 0
        self.white_score = 0

    def evaluate_window(self, window, player, opponent):
        player_count = window.count(player)

        if opponent in window:
            return 0

        return SCORE.get(player_count , 0) * player_count

    def evaluate_line(self, line, board, player, opponent):

        total_score = 0

        for start in range(len(line.nodes) - WIN_LENGTH + 1):
            window_nodes = line.nodes[start:start + WIN_LENGTH]

            window = []

            for node in window_nodes:
                row, col = board._from_node(node)
                window.append(board.matrix[row][col])

            total_score += self.evaluate_window(window, player, opponent)

        return total_score

    def evaluate_player(self, board, player, opponent):
        total_score = 0

        all_lines = board.rows + board.columns + board.main_diagonals + board.opposite_diagonals

        for line in all_lines:
            total_score += self.evaluate_line(
                line, board, player, opponent
            )

        return total_score

    def evaluate(self, board):

        self.black_score = self.evaluate_player(board, Black, White)

        self.white_score = self.evaluate_player(board, White, Black)

        return self.black_score - self.white_score

from src.game.Constants import Black, White, SCORE, WIN_LENGTH


class Heuristic:
    """Heuristic 1: 5-cell sliding-window evaluation."""

    name = "Heuristic 1 (Sliding Window)"

    def __init__(self):
        self.black_score = 0
        self.white_score = 0

    def evaluate_window(self, window, player, opponent):
        if opponent in window:
            return 0

        player_count = window.count(player)
        return SCORE.get(player_count, 0)

    def evaluate_line(self, line, board, player, opponent):
        nodes = line.nodes
        line_len = len(nodes)
        if line_len < WIN_LENGTH:
            return 0

        matrix = board.matrix
        coords = board.node_coords
        line_values = [matrix[coords[n][0]][coords[n][1]] for n in nodes]

        total_score = 0

        for start in range(line_len - WIN_LENGTH + 1):
            player_count = 0
            blocked = False

            for idx in range(start, start + WIN_LENGTH):
                cell = line_values[idx]
                if cell == opponent:
                    blocked = True
                    break
                if cell == player:
                    player_count += 1

            if not blocked and player_count > 0:
                total_score += SCORE.get(player_count, 0)

        return total_score

    def evaluate_player(self, board, player, opponent):
        total_score = 0

        for line in board.all_lines:
            total_score += self.evaluate_line(line, board, player, opponent)

        return total_score

    def evaluate(self, board):
        self.black_score = self.evaluate_player(board, Black, White)
        self.white_score = self.evaluate_player(board, White, Black)

        return self.black_score - self.white_score
from src.game.Constants import Black, White, Empty, WIN_LENGTH


class Heuristic2:
    """Heuristic 2: Contiguous threat-pattern evaluation (open vs. closed ends)."""

    name = "Heuristic 2 (Open/Closed Patterns)"

    PATTERN_SCORES = {
        "open_one": 1,
        "closed_one": 0.5,
        "open_two": 10,
        "closed_two": 5,
        "open_three": 100,
        "closed_three": 50,
        "open_four": 10000,
        "closed_four": 5000,
        "five": 100000,
    }

    COUNT_NAMES = ("", "one", "two", "three", "four")

    def __init__(self):
        self.black_score = 0
        self.white_score = 0

    def get_pattern_score(self, stone_count, open_ends, allow_overline=False):
        if stone_count == WIN_LENGTH:
            return self.PATTERN_SCORES["five"]

        if stone_count > WIN_LENGTH:
            if allow_overline:
                return self.PATTERN_SCORES["five"]
            return 0

        if open_ends == 2:
            pattern_type = "open"
        elif open_ends == 1:
            pattern_type = "closed"
        else:
            return 0

        pattern_name = f"{pattern_type}_{self.COUNT_NAMES[stone_count]}"
        return self.PATTERN_SCORES[pattern_name]

    def evaluate_line(self, line, board, player):
        nodes = line.nodes
        line_len = len(nodes)
        if line_len < WIN_LENGTH:
            return 0

        matrix = board.matrix
        coords = board.node_coords
        allow_overline = getattr(board, "allow_overline", False)

        total_score = 0
        i = 0

        while i < line_len:
            row, col = coords[nodes[i]]
            if matrix[row][col] != player:
                i += 1
                continue

            start = i
            count = 0

            while i < line_len:
                r, c = coords[nodes[i]]
                if matrix[r][c] != player:
                    break
                count += 1
                i += 1

            open_ends = 0

            if start > 0:
                r, c = coords[nodes[start - 1]]
                if matrix[r][c] == Empty:
                    open_ends += 1

            if i < line_len:
                r, c = coords[nodes[i]]
                if matrix[r][c] == Empty:
                    open_ends += 1

            total_score += self.get_pattern_score(count, open_ends, allow_overline)

        return total_score

    def evaluate_player(self, board, player):
        total_score = 0

        for line in board.all_lines:
            total_score += self.evaluate_line(line, board, player)

        return total_score

    def evaluate(self, board):
        self.black_score = self.evaluate_player(board, Black)
        self.white_score = self.evaluate_player(board, White)

        return self.black_score - self.white_score
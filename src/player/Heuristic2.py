from src.game.Constants import Black, White, Empty

class Heuristic2:

    def __init__(self):
        self.black_score = 0
        self.white_score = 0

    PATTERN_SCORES  = {
        "open_one": 1,
        "closed_one": 0.5,

        "open_two": 10,
        "closed_two": 5,

        "open_three": 100,
        "closed_three": 50,

        "open_four": 10000,
        "closed_four": 5000,

        "five": 100000
    }     

    def get_pattern_score(self, stone_count, open_ends):

        if stone_count >= 5:
            return self.PATTERN_SCORES["five"]

        if open_ends == 2:
            pattern_type = "open"

        elif open_ends == 1:
            pattern_type = "closed"

        else:
            return 0

        pattern_name = f"{pattern_type}_{['', 'one','two','three','four'][stone_count]}"

        return self.PATTERN_SCORES[pattern_name]

    def evaluate_line(self, line, board, player):

        #new

        if len(line.nodes) < WIN_LENGTH:
            return 0

        total_score = 0
        i = 0

        while i < len(line.nodes):

            row,col = board._from_node(line.nodes[i])
            current = board.matrix[row][col]

            if current != player:
                i += 1
                continue

            start = i
            count = 0

            while i < len(line.nodes):

                row, col = board._from_node(line.nodes[i])

                if board.matrix[row][col] != player:
                    break

                count += 1
                i += 1

            open_ends = 0

            if start > 0:
                row, col = board._from_node(line.nodes[start - 1])

                if board.matrix[row][col] == Empty:
                    open_ends += 1

            if i < len(line.nodes):
                row, col = board._from_node(line.nodes[i])

                if board.matrix[row][col] == Empty:
                    open_ends += 1

            total_score += self.get_pattern_score(count, open_ends)

        return total_score

    def evaluate_player(self, board, player):

        total_score = 0

        all_lines = (
            board.rows
            + board.columns
            + board.main_diagonals
            + board.opposite_diagonals
        )

        for line in all_lines:
            total_score += self.evaluate_line(line, board, player)

        return total_score

    def evaluate(self, board):

        self.black_score = self.evaluate_player(board, Black)

        self.white_score = self.evaluate_player(board, White)

        return self.black_score - self.white_score          

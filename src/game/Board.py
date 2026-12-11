from src.game.Constants import (
    Empty,
    Black,
    White,
    MIN_BOARD_SIZE,
    MAX_BOARD_SIZE,
    WIN_LENGTH,
)
from src.game.BoardLine import BoardLine


class Board:

    def __init__(self, size, allow_overline=False):

        if not MIN_BOARD_SIZE <= size <= MAX_BOARD_SIZE:
            raise ValueError(
                f"Board size must be between {MIN_BOARD_SIZE} and {MAX_BOARD_SIZE}"
            )

        self.size = size
        self.allow_overline = allow_overline

        self.matrix = [
            [Empty for _ in range(size)]
            for _ in range(size)
        ]

        self.rows = []
        self.columns = []
        self.main_diagonals = []
        self.opposite_diagonals = []

        self.empty_nodes = set(range(size * size))
        self.non_empty_nodes = set()

        # Precompute (row, col) lookup for fast node decoding during search
        self.node_coords = [
            divmod(node, size)
            for node in range(size * size)
        ]

        self.node_to_lines = {
            node: []
            for node in range(size * size)
        }

        self._build_lines()

    def _to_node(self, row, col):
        return row * self.size + col

    def _from_node(self, node):
        return self.node_coords[node]

    def _build_rows(self):
        for row in range(self.size):
            nodes = []
            for col in range(self.size):
                node = self._to_node(row, col)
                nodes.append(node)
            self.rows.append(BoardLine(nodes))

    def _build_columns(self):
        for col in range(self.size):
            nodes = []
            for row in range(self.size):
                node = self._to_node(row, col)
                nodes.append(node)
            self.columns.append(BoardLine(nodes))

    def _build_main_diagonals(self):
        # Diagonals starting from the top row
        for col in range(self.size):
            nodes = []
            row = 0
            current_col = col

            while row < self.size and current_col < self.size:
                nodes.append(self._to_node(row, current_col))
                row += 1
                current_col += 1

            self.main_diagonals.append(BoardLine(nodes))

        # Diagonals starting from the left column
        for row in range(1, self.size):
            nodes = []
            current_row = row
            col = 0

            while current_row < self.size and col < self.size:
                nodes.append(self._to_node(current_row, col))
                current_row += 1
                col += 1

            self.main_diagonals.append(BoardLine(nodes))

    def _build_opposite_diagonals(self):
        # Diagonals starting from the top row
        for col in range(self.size):
            nodes = []
            row = 0
            current_col = col

            while row < self.size and current_col >= 0:
                nodes.append(self._to_node(row, current_col))
                row += 1
                current_col -= 1

            self.opposite_diagonals.append(BoardLine(nodes))

        # Diagonals starting from the right column
        for row in range(1, self.size):
            nodes = []
            current_row = row
            col = self.size - 1

            while current_row < self.size and col >= 0:
                nodes.append(self._to_node(current_row, col))
                current_row += 1
                col -= 1

            self.opposite_diagonals.append(BoardLine(nodes))

    def _build_lines(self):
        self._build_rows()
        self._build_columns()
        self._build_main_diagonals()
        self._build_opposite_diagonals()
        self.all_lines = (
            self.rows
            + self.columns
            + self.main_diagonals
            + self.opposite_diagonals
        )
        self._build_node_to_lines()

    def get_cell(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            raise IndexError("Cell coordinates are out of board bounds")

        return self.matrix[row][col]

    def is_valid_move(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False

        return self.matrix[row][col] == Empty

    def make_move(self, row, col, player):
        if player not in (Black, White):
            return False

        if not self.is_valid_move(row, col):
            return False

        self.matrix[row][col] = player

        node = self._to_node(row, col)
        self.empty_nodes.remove(node)
        self.non_empty_nodes.add(node)

        return True

    def undo_move(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False

        if self.matrix[row][col] == Empty:
            return False

        self.matrix[row][col] = Empty

        node = self._to_node(row, col)
        self.non_empty_nodes.remove(node)
        self.empty_nodes.add(node)

        return True

    def is_full(self):
        return len(self.empty_nodes) == 0

    def _is_winning_count(self, count):
        if self.allow_overline:
            return count >= WIN_LENGTH
        return count == WIN_LENGTH

    def check_win(self, row, col, player):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return False

        if self.matrix[row][col] != player:
            return False

        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1),
        ]

        for dr, dc in directions:
            count = 1
            count += self.count_direction(row + dr, col + dc, player, dr, dc)
            count += self.count_direction(row - dr, col - dc, player, -dr, -dc)

            if self._is_winning_count(count):
                return True

        return False

    def get_winning_line(self, row, col, player):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return []

        if self.matrix[row][col] != player:
            return []

        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1),
        ]

        for dr, dc in directions:
            neg_cells = []
            r, c = row - dr, col - dc
            while 0 <= r < self.size and 0 <= c < self.size and self.matrix[r][c] == player:
                neg_cells.append([r, c])
                r -= dr
                c -= dc

            pos_cells = []
            r, c = row + dr, col + dc
            while 0 <= r < self.size and 0 <= c < self.size and self.matrix[r][c] == player:
                pos_cells.append([r, c])
                r += dr
                c += dc

            full_line = list(reversed(neg_cells)) + [[row, col]] + pos_cells
            if self._is_winning_count(len(full_line)):
                return full_line

        return []

    def count_direction(self, row, col, player, dr, dc):
        count = 0

        while (
            0 <= row < self.size
            and 0 <= col < self.size
            and self.matrix[row][col] == player
        ):
            count += 1
            row += dr
            col += dc

        return count

    def is_game_over(self, row, col, player):
        if self.check_win(row, col, player):
            return True
        if self.is_full():
            return True

        return False

    def get_available_moves(self):
        return list(self.empty_nodes)

    def _build_node_to_lines(self):
        for line in self.all_lines:
            for node in line.nodes:
                self.node_to_lines[node].append(line)

    def get_lines_for_node(self, node):
        if node not in self.node_to_lines:
            return []

        return self.node_to_lines[node]

    def get_winner(self, row, col, player):
        if self.check_win(row, col, player):
            return player

        return Empty

    def should_check_draw(self):
        threshold = self.size // 2

        for row in self.matrix:
            if all(cell == Empty for cell in row):
                return False

            if sum(cell != Empty for cell in row) < threshold:
                return False

        return True

    def has_potential_win(self, player, opponent):
        for line in self.all_lines:
            if len(line.nodes) < WIN_LENGTH:
                continue

            for start in range(len(line.nodes) - WIN_LENGTH + 1):
                window_nodes = line.nodes[start:start + WIN_LENGTH]
                has_opponent = False
                for node in window_nodes:
                    row, col = self.node_coords[node]
                    if self.matrix[row][col] == opponent:
                        has_opponent = True
                        break

                if not has_opponent:
                    return True

        return False

    def display(self):
        symbols = {
            Empty: ".",
            Black: "B",
            White: "W",
        }

        print("\n  " + " ".join(str(col) for col in range(self.size)))

        for row in range(self.size):
            print(
                row,
                " ".join(symbols[cell] for cell in self.matrix[row]),
            )

        print()
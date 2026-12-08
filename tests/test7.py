import random

from Board import Board
from Heuristic import Heuristic
from Constants import Empty, Black, White, SCORE, WIN_LENGTH


# --------------------------------------------------
# Independent reference implementation
# --------------------------------------------------

def reference_evaluate_player(board, player, opponent):

    total_score = 0

    for node in board.non_empty_nodes:

        row, col = board._from_node(node)

        if board.matrix[row][col] != player:
            continue

        for line in board.get_lines_for_node(node):

            node_index = line.nodes.index(node)

            first_start = max(0, node_index - WIN_LENGTH + 1)
            last_start = min(
                node_index,
                len(line.nodes) - WIN_LENGTH
            )

            for start in range(first_start, last_start + 1):

                window_nodes = line.nodes[start:start + WIN_LENGTH]

                window = []

                for current_node in window_nodes:
                    r, c = board._from_node(current_node)
                    window.append(board.matrix[r][c])

                if opponent in window:
                    continue

                player_count = window.count(player)

                total_score += SCORE.get(player_count, 0)

    return total_score


# --------------------------------------------------
# Compare actual and reference implementations
# --------------------------------------------------

def verify_board(board, heuristic):

    black_actual = heuristic.evaluate_player(
        board, Black, White
    )

    white_actual = heuristic.evaluate_player(
        board, White, Black
    )

    black_expected = reference_evaluate_player(
        board, Black, White
    )

    white_expected = reference_evaluate_player(
        board, White, Black
    )

    assert black_actual == black_expected, (
        f"Black mismatch: actual={black_actual}, "
        f"expected={black_expected}"
    )

    assert white_actual == white_expected, (
        f"White mismatch: actual={white_actual}, "
        f"expected={white_expected}"
    )

    assert heuristic.evaluate(board) == (
        black_expected - white_expected
    )


# --------------------------------------------------
# Test 1: Empty boards
# --------------------------------------------------

def test_empty_boards():

    for size in range(5, 19):

        board = Board(size)
        heuristic = Heuristic()

        verify_board(board, heuristic)

    print("Empty boards: PASSED")


# --------------------------------------------------
# Test 2: Boundary positions
# --------------------------------------------------

def test_boundaries():

    positions = [
        [(0, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 0), (2, 0)],
        [(0, 0), (1, 1), (2, 2)],
        [(0, 14), (1, 13), (2, 12)],
        [(14, 14), (13, 14), (12, 14)],
        [(14, 0), (13, 1), (12, 2)]
    ]

    for stones in positions:

        board = Board(15)
        heuristic = Heuristic()

        for row, col in stones:
            board.make_move(row, col, Black)

        verify_board(board, heuristic)

    print("Boundary positions: PASSED")


# --------------------------------------------------
# Test 3: Different board sizes
# --------------------------------------------------

def test_board_sizes():

    for size in range(5, 19):

        board = Board(size)
        heuristic = Heuristic()

        for i in range(size):

            board.make_move(i, i, Black)

            if i % 2 == 0:
                board.make_move(i, size - 1 - i, White)

        verify_board(board, heuristic)

    print("Board sizes: PASSED")


# --------------------------------------------------
# Test 4: Random stress testing
# --------------------------------------------------

def test_random_boards():

    random.seed(42)

    for size in range(5, 19):

        for test_number in range(20):

            board = Board(size)
            heuristic = Heuristic()

            nodes = list(range(size * size))
            random.shuffle(nodes)

            number_of_moves = random.randint(
                0, size * size
            )

            for node in nodes[:number_of_moves]:

                row, col = board._from_node(node)

                player = random.choice([Black, White])

                board.make_move(row, col, player)

            verify_board(board, heuristic)

    print("Random stress tests: PASSED")


# --------------------------------------------------
# Run everything
# --------------------------------------------------

if __name__ == "__main__":

    test_empty_boards()
    test_boundaries()
    test_board_sizes()
    test_random_boards()

    print("\nALL TESTS PASSED!")
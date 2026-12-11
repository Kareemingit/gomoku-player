Empty = 0
Black = 1
White = 2

SCORE = {
    1: 1,
    2: 10,
    3: 100,
    4: 1000,
    5: 10000,
}

# Finite win score so JSON serialization (FastAPI) never fails on float("inf")
# and Minimax can prefer faster wins using (WIN_SCORE + depth).
WIN_SCORE = 10_000_000

MIN_BOARD_SIZE = 5
MAX_BOARD_SIZE = 19
DEFAULT_BOARD_SIZE = 15
WIN_LENGTH = 5

MAX_SEARCH_DEPTH = 5

DIFFICULTY_LEVELS = ("easy", "medium", "hard", "adaptive", "custom")
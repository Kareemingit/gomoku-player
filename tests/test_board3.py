from Board import Board
from Constants import Empty, Black, White


# test main diagonal
board = Board(5)

print("Rows:", len(board.rows))
print("Columns:", len(board.columns))
print("Main diagonals:", len(board.main_diagonals))
print("Opposite diagonals:", len(board.opposite_diagonals))

print("Lines containing node 12 :",
      len(board.get_lines_for_node(12)))
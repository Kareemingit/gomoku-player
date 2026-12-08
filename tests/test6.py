from Board import Board
from Heuristic import Heuristic

from Constants import Black, White

board = Board(15)

heuristic = Heuristic()

board.make_move(7,6, Black)
board.make_move(7,7, White)
board.make_move(7,8, Black)

print("Black score: ", heuristic.evaluate_player(board, Black, White))
print("White score: ", heuristic.evaluate_player(board, White, Black))
print("Final evaluation: ", heuristic.evaluate(board))
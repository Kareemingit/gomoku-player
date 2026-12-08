from Board import Board

from Heuristic import Heuristic

board = Board(5)
heuristic = Heuristic()

print(heuristic.evaluate(board))
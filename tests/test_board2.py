from Board import Board
from Constants import Empty, Black, White

board = Board(5)

board.make_move(0, 0, Black)
board.make_move(1,1, White)
board.make_move(2,2, Black)

board.display()
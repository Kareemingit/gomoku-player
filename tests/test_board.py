from Board import Board
from Constants import Empty, Black, White

board = Board(5)

#test 1 : initial board

assert board.is_full() == False
assert len(board.empty_nodes) == 25


#test 2 : make a move

assert board.make_move(0, 0, Black)
assert board.matrix[0][0] == Black

#test 3 : reject an occupied position 

assert not board.make_move(0, 0 , White)

# test 4: Undo a move

assert board.undo_move(0,0)
assert board.matrix[0][0] == Empty

#test 5: detect a horizontal win
for col in range(5):
    board.make_move(0, col, Black)


assert board.check_win(0, 2, Black)


#test 6 : detect a vertical win
board = Board(5)

for row in range(5):
    board.make_move(row, 2, White)

assert board.check_win(2,2, White)

print("All tests passed!")
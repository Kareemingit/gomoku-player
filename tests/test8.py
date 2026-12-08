from Board import Board
from Heuristic import Heuristic
from Minimax import Minimax
from Constants import Black

board = Board(15)
heuristic = Heuristic()

ai = Minimax(
    player=Black,
    depth=2,
    heuristic=heuristic
)

best_move = ai.get_best_move(board)

print("Best move:", board._from_node(best_move))
print("Candidate scores:", ai.candidate_scores)
print("Best score:", ai.best_score)
print("Nodes explored:", ai.nodes_explored)
print("Alpha-beta cutoffs:", ai.alpha_beta_cutoffs)
print("Thinking time:", ai.thinking_time)
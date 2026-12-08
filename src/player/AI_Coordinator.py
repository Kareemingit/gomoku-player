from Constants import Black, White
from Heuristic import Heuristic
from Minimax import Minimax



class AI_Coordinator:

    def __init__(self, player, depth):

        if player not in (Black, White):
            raise ValueError("AI player must be BLACK or WHITE.")

        self.player = player
        self.heuristic = Heuristic()

        self.minimax = Minimax(
            self.player,
            depth,
            self.heuristic
        )

    def get_best_move(self, board):

        return self.minimax.get_best_move(board)

    def get_statistics(self, board):

        candidate_scores = []

        for node, score in self.minimax.candidate_scores:
            row, col = board._from_node(node)

            candidate_scores.append({
                "move": (row, col), 
                "score": score
            })

        return {
            "candidate_scores": self.minimax.candidate_scores,
            "best_score": self.minimax.best_score,
            "depth" : self.minimax.depth,
            "nodes_explored": self.minimax.nodes_explored,
            "alpha_beta_cutoffs": self.minimax.alpha_beta_cutoffs,
            "thinking_time": self.minimax.thinking_time
        }

    def get_board_evaluation(self, board):

        evaluation = self.heuristic.evaluate(board)

        return {
            "black_score": self.heuristic.black_score,
            "white_score": self.heuristic.white_score,
            "evaluation": evaluation
        }
    

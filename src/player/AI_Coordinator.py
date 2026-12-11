from src.game.Constants import Black, White
from src.player.Heuristic import Heuristic
from src.player.Heuristic2 import Heuristic2
from src.player.Minimax import Minimax



class AI_Coordinator:

    def __init__(self, player, depth, heuristic_number=1, use_alpha_beta=True):

        if player not in (Black, White):
            raise ValueError("AI player must be BLACK or WHITE.")

        if heuristic_number not in (1,2):
            raise ValueError("Heuristic number must be 1 or 2.")

        self.player = player

        if heuristic_number == 1:
            self.heuristic = Heuristic()

        else:
            self.heuristic = Heuristic2()

        self.minimax = Minimax(
            self.player,
            depth,
            self.heuristic,
            use_alpha_beta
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
            "candidate_scores": candidate_scores,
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

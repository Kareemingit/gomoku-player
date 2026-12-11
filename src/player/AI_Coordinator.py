from src.game.Constants import (
    Black,
    White,
    DIFFICULTY_LEVELS,
    MAX_SEARCH_DEPTH,
)
from src.player.Heuristic import Heuristic
from src.player.Heuristic2 import Heuristic2
from src.player.Minimax import Minimax


class AI_Coordinator:

    def __init__(
        self,
        player,
        depth=2,
        heuristic_number=1,
        use_alpha_beta=True,
        difficulty="custom",
    ):

        if player not in (Black, White):
            raise ValueError("AI player must be BLACK or WHITE.")

        if heuristic_number not in (1, 2):
            raise ValueError("Heuristic number must be 1 or 2.")

        difficulty = difficulty.lower()
        if difficulty not in DIFFICULTY_LEVELS:
            raise ValueError(f"Difficulty must be one of {DIFFICULTY_LEVELS}.")

        self.player = player
        self.difficulty = difficulty
        self.use_alpha_beta = use_alpha_beta
        self.heuristic_number = heuristic_number
        self.depth = depth

        # Used only to measure tactical balance during adaptive mode
        self._adaptive_evaluator = Heuristic2()
        self.adaptive_level = difficulty
        self.adaptive_reason = "Manual configuration"

        self._apply_difficulty_preset(depth, heuristic_number)
        self._build_engine()

    def _apply_difficulty_preset(self, requested_depth, requested_heuristic):
        if self.difficulty == "easy":
            self.depth = 1
            self.heuristic_number = 1
            self.adaptive_level = "easy"
            self.adaptive_reason = "Fixed Easy preset (Depth 1, Heuristic 1)"
        elif self.difficulty == "medium":
            self.depth = 2
            self.heuristic_number = 2
            self.adaptive_level = "medium"
            self.adaptive_reason = "Fixed Medium preset (Depth 2, Heuristic 2)"
        elif self.difficulty == "hard":
            self.depth = 3
            self.heuristic_number = 2
            self.adaptive_level = "hard"
            self.adaptive_reason = "Fixed Hard preset (Depth 3, Heuristic 2)"
        elif self.difficulty == "adaptive":
            self.depth = 2
            self.heuristic_number = 1
            self.adaptive_level = "medium"
            self.adaptive_reason = "Adaptive starting level (Depth 2, Heuristic 1)"
        else:
            self.depth = requested_depth
            self.heuristic_number = requested_heuristic
            self.adaptive_level = "custom"
            self.adaptive_reason = (
                f"Custom settings (Depth {self.depth}, Heuristic {self.heuristic_number})"
            )

    def _build_engine(self):
        if self.heuristic_number == 1:
            self.heuristic = Heuristic()
        else:
            self.heuristic = Heuristic2()

        self.minimax = Minimax(
            self.player,
            self.depth,
            self.heuristic,
            self.use_alpha_beta,
        )

    def update_settings(
        self,
        depth=None,
        heuristic_number=None,
        use_alpha_beta=None,
        difficulty=None,
    ):
        if use_alpha_beta is not None:
            self.use_alpha_beta = bool(use_alpha_beta)

        if difficulty is not None:
            difficulty = difficulty.lower()
            if difficulty not in DIFFICULTY_LEVELS:
                raise ValueError(f"Difficulty must be one of {DIFFICULTY_LEVELS}.")
            self.difficulty = difficulty

        new_depth = self.depth if depth is None else int(depth)
        new_heuristic = (
            self.heuristic_number
            if heuristic_number is None
            else int(heuristic_number)
        )

        if not 1 <= new_depth <= MAX_SEARCH_DEPTH:
            raise ValueError(f"Search depth must be between 1 and {MAX_SEARCH_DEPTH}.")

        if new_heuristic not in (1, 2):
            raise ValueError("Heuristic number must be 1 or 2.")

        self._apply_difficulty_preset(new_depth, new_heuristic)
        self._build_engine()

    def adapt_to_board(self, board, human_player):
        """
        Dynamically adapts depth and heuristic in 'adaptive' mode based on
        board size (real-time responsiveness) and human tactical pressure.
        Uses only Minimax + Alpha-Beta + Heuristic 1/2 (no extra algorithms).
        """
        if self.difficulty != "adaptive":
            return

        moves_played = len(board.non_empty_nodes)
        max_depth_for_size = 3 if board.size >= 10 else 4

        raw_eval = self._adaptive_evaluator.evaluate(board)
        # Positive human_advantage means human is ahead on threats/patterns
        human_advantage = raw_eval if human_player == Black else -raw_eval

        if moves_played < 3:
            target_depth = 2
            target_heuristic = 1
            level = "medium"
            reason = "Opening phase: balanced Depth 2 + Heuristic 1"
        elif human_advantage >= 80:
            target_depth = max_depth_for_size
            target_heuristic = 2
            level = "hard"
            reason = (
                f"Human showing strong pressure (adv={human_advantage:.1f}): "
                f"upgraded to Depth {target_depth} + Heuristic 2"
            )
        elif human_advantage <= -250:
            target_depth = 1
            target_heuristic = 1
            level = "easy"
            reason = (
                f"AI strongly ahead (adv={human_advantage:.1f}): "
                "lowered to Depth 1 + Heuristic 1 for fair challenge"
            )
        else:
            target_depth = 2
            target_heuristic = 2
            level = "medium"
            reason = (
                f"Balanced mid-game (adv={human_advantage:.1f}): "
                "using Depth 2 + Heuristic 2"
            )

        self.adaptive_level = level
        self.adaptive_reason = reason

        if target_depth != self.depth or target_heuristic != self.heuristic_number:
            self.depth = target_depth
            self.heuristic_number = target_heuristic
            self._build_engine()

    def get_best_move(self, board):
        return self.minimax.get_best_move(board)

    def get_statistics(self, board):
        candidate_scores = []

        for node, score in self.minimax.candidate_scores:
            row, col = board._from_node(node)
            candidate_scores.append({
                "move": [row, col],
                "score": score,
            })

        return {
            "candidate_scores": candidate_scores,
            "best_score": self.minimax.best_score,
            "depth": self.minimax.depth,
            "heuristic_number": self.heuristic_number,
            "heuristic_name": getattr(self.heuristic, "name", f"Heuristic {self.heuristic_number}"),
            "use_alpha_beta": self.use_alpha_beta,
            "difficulty": self.difficulty,
            "adaptive_level": self.adaptive_level,
            "adaptive_reason": self.adaptive_reason,
            "nodes_explored": self.minimax.nodes_explored,
            "alpha_beta_cutoffs": self.minimax.alpha_beta_cutoffs,
            "thinking_time": self.minimax.thinking_time,
        }

    def get_board_evaluation(self, board):
        evaluation = self.heuristic.evaluate(board)

        return {
            "black_score": self.heuristic.black_score,
            "white_score": self.heuristic.white_score,
            "evaluation": evaluation,
        }
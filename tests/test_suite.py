import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.game.Board import Board
from src.game.Constants import Empty, Black, White
from src.game.GameCoordinator import GameCoordinator
from src.player.Heuristic import Heuristic
from src.player.Heuristic2 import Heuristic2
from src.player.Minimax import Minimax
from src.player.AI_Coordinator import AI_Coordinator


class TestGomokuProject(unittest.TestCase):

    def test_board_make_and_undo(self):
        board = Board(15)
        self.assertTrue(board.make_move(7, 7, Black))
        self.assertFalse(board.make_move(7, 7, White))
        self.assertEqual(board.get_cell(7, 7), Black)
        self.assertTrue(board.undo_move(7, 7))
        self.assertEqual(board.get_cell(7, 7), Empty)

    def test_exact_five_and_overline_rule(self):
        # Standard Gomoku: 6 in a row is an overline (NOT a win)
        board_strict = Board(10, allow_overline=False)
        for col in range(6):
            board_strict.make_move(4, col, Black)
        self.assertFalse(board_strict.check_win(4, 2, Black))

        # Exact 5 stones MUST win
        board_strict.undo_move(4, 5)
        self.assertTrue(board_strict.check_win(4, 2, Black))
        self.assertEqual(len(board_strict.get_winning_line(4, 2, Black)), 5)

        # Freestyle mode: 6 in a row counts as a win
        board_free = Board(10, allow_overline=True)
        for col in range(6):
            board_free.make_move(4, col, Black)
        self.assertTrue(board_free.check_win(4, 2, Black))

    def test_heuristics_evaluate_without_error(self):
        board = Board(15, allow_overline=False)
        board.make_move(7, 7, Black)
        board.make_move(7, 8, Black)
        board.make_move(7, 9, Black)
        board.make_move(8, 7, White)

        h1 = Heuristic()
        h2 = Heuristic2()

        self.assertGreater(h1.evaluate(board), 0)
        self.assertGreater(h2.evaluate(board), 0)

    def test_alpha_beta_matches_minimax_and_prunes(self):
        board = Board(9, allow_overline=False)
        setup = [
            (4, 4, Black),
            (4, 5, White),
            (3, 4, Black),
            (5, 5, White),
        ]
        for r, c, p in setup:
            board.make_move(r, c, p)

        for heuristic_cls in (Heuristic, Heuristic2):
            mm = Minimax(Black, depth=2, heuristic=heuristic_cls(), use_alpha_beta=False)
            ab = Minimax(Black, depth=2, heuristic=heuristic_cls(), use_alpha_beta=True)

            mm.get_best_move(board)
            ab.get_best_move(board)

            self.assertEqual(mm.best_score, ab.best_score)
            self.assertEqual(mm.alpha_beta_cutoffs, 0)
            self.assertLessEqual(ab.nodes_explored, mm.nodes_explored)

    def test_adaptive_difficulty_adjusts(self):
        board = Board(15, allow_overline=False)
        # Create strong human (Black) threat: open three
        board.make_move(7, 6, Black)
        board.make_move(7, 7, Black)
        board.make_move(7, 8, Black)
        board.make_move(0, 0, White)

        ai = AI_Coordinator(White, depth=2, heuristic_number=1, use_alpha_beta=True, difficulty="adaptive")
        ai.adapt_to_board(board, human_player=Black)

        self.assertEqual(ai.adaptive_level, "hard")
        self.assertEqual(ai.heuristic_number, 2)
        self.assertEqual(ai.depth, 3)

    def test_game_coordinator_and_undo(self):
        game = GameCoordinator(
            board_size=9,
            depth=1,
            human_player=Black,
            heuristic_number=2,
            use_alpha_beta=True,
            allow_overline=False,
            difficulty="custom",
        )
        self.assertEqual(game.play_human_turn(4, 4), "continue")
        ai_move, result = game.play_ai_turn()
        self.assertIsNotNone(ai_move)
        self.assertEqual(result, "continue")
        self.assertEqual(len(game.move_history), 2)

        self.assertTrue(game.undo_last_turn())
        self.assertEqual(len(game.move_history), 0)
        self.assertEqual(game.current_player, Black)


if __name__ == "__main__":
    unittest.main(verbosity=2)
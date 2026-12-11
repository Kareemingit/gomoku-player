from src.game.Constants import Black, White
from src.game.Board import Board
from src.player.AI_Coordinator import AI_Coordinator


class GameCoordinator:

    def __init__(
        self,
        board_size,
        depth,
        human_player,
        heuristic_number=1,
        use_alpha_beta=True,
        allow_overline=False,
        difficulty="custom",
    ):

        if human_player not in (Black, White):
            raise ValueError("Human player must be BLACK or WHITE.")

        self.board_size = board_size
        self.allow_overline = allow_overline
        self.board = Board(board_size, allow_overline=allow_overline)

        self.human_player = human_player
        self.ai_player = White if human_player == Black else Black

        self.ai_coordinator = AI_Coordinator(
            player=self.ai_player,
            depth=depth,
            heuristic_number=heuristic_number,
            use_alpha_beta=use_alpha_beta,
            difficulty=difficulty,
        )

        self.current_player = Black
        self.game_over = False
        self.winner = None
        self.winning_line = []
        self.move_history = []
        self.last_move = None

    def play_human_turn(self, row, col):
        if self.game_over:
            return "game_over"

        if self.current_player != self.human_player:
            return "not_your_turn"

        if not self.board.is_valid_move(row, col):
            return "invalid"

        self.board.make_move(row, col, self.human_player)
        self._record_move(row, col, self.human_player)

        return self._update_game_state(row, col, self.human_player)

    def _record_move(self, row, col, player):
        move_entry = {
            "move_number": len(self.move_history) + 1,
            "player": player,
            "row": row,
            "col": col,
        }
        self.move_history.append(move_entry)
        self.last_move = [row, col]

    def _update_game_state(self, row, col, player):
        if self.board.check_win(row, col, player):
            self.game_over = True
            self.winner = player
            self.winning_line = self.board.get_winning_line(row, col, player)
            return "win"

        if self.board.is_full():
            self.game_over = True
            return "draw"

        if self.board.should_check_draw():
            black_can_win = self.board.has_potential_win(Black, White)
            white_can_win = self.board.has_potential_win(White, Black)

            if not black_can_win and not white_can_win:
                self.game_over = True
                return "draw"

        self.current_player = White if player == Black else Black
        return "continue"

    def play_ai_turn(self):
        if self.game_over:
            return None, "game_over"

        if self.current_player != self.ai_player:
            return None, "not_ai_turn"

        # Dynamically adjust depth/heuristic if adaptive mode is active
        self.ai_coordinator.adapt_to_board(self.board, self.human_player)

        best_move = self.ai_coordinator.get_best_move(self.board)

        if best_move is None:
            if self.board.is_full():
                self.game_over = True
                return None, "draw"
            return None, "no_move_found"

        row, col = self.board._from_node(best_move)
        self.board.make_move(row, col, self.ai_player)
        self._record_move(row, col, self.ai_player)

        result = self._update_game_state(row, col, self.ai_player)
        return (row, col), result

    def undo_last_turn(self):
        """Undoes back to the human player's previous turn."""
        if not self.move_history:
            return False

        undone = False

        # If it is human's turn (or AI just won), pop AI move then human move
        if self.move_history[-1]["player"] == self.ai_player:
            if len(self.move_history) == 1 and self.ai_player == Black:
                return False
            last = self.move_history.pop()
            self.board.undo_move(last["row"], last["col"])
            undone = True

        if self.move_history and self.move_history[-1]["player"] == self.human_player:
            last = self.move_history.pop()
            self.board.undo_move(last["row"], last["col"])
            undone = True

        if not undone:
            return False

        self.game_over = False
        self.winner = None
        self.winning_line = []
        self.current_player = self.human_player
        if self.move_history:
            prev = self.move_history[-1]
            self.last_move = [prev["row"], prev["col"]]
        else:
            self.last_move = None

        return True

    def update_ai_settings(
        self,
        depth=None,
        heuristic_number=None,
        use_alpha_beta=None,
        difficulty=None,
    ):
        self.ai_coordinator.update_settings(
            depth=depth,
            heuristic_number=heuristic_number,
            use_alpha_beta=use_alpha_beta,
            difficulty=difficulty,
        )

    def get_ai_statistics(self):
        return self.ai_coordinator.get_statistics(self.board)

    def get_board_evaluation(self):
        return self.ai_coordinator.get_board_evaluation(self.board)

    def get_board_state(self):
        return [row.copy() for row in self.board.matrix]

    def get_game_status(self):
        return {
            "board_size": self.board_size,
            "allow_overline": self.allow_overline,
            "current_player": self.current_player,
            "human_player": self.human_player,
            "ai_player": self.ai_player,
            "game_over": self.game_over,
            "winner": self.winner,
            "winning_line": self.winning_line,
            "last_move": self.last_move,
            "moves_count": len(self.move_history),
        }
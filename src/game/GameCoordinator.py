from src.game.Constants import Black, White
from src.game.Board import Board
from src.player.AI_Coordinator import AI_Coordinator


class GameCoordinator:

    def __init__(self, board_size, depth, human_player , heuristic_number=1, use_alpha_beta=True):

        if human_player not in (Black, White):
            raise ValueError("Human player must be BLACK or WHITE.")

        self.board = Board(board_size)

        self.human_player = human_player
        self.ai_player = White if human_player == Black else Black

        self.ai_coordinator = AI_Coordinator(
            self.ai_player,
            depth,
            heuristic_number,
            use_alpha_beta
        )

        self.current_player = Black

        self.game_over = False
        self.winner = None

    def play_human_turn(self, row, col):

        if self.game_over:
            return "game_over"

        if self.current_player != self.human_player:
            return "not_your_turn"

        if not self.board.is_valid_move(row, col):
            return "invalid"

        self.board.make_move(row, col, self.human_player)

        return self._update_game_state(row, col, self.human_player)

    def _update_game_state(self, row, col, player):

        if self.board.check_win(row, col, player):
            self.game_over = True
            self.winner = player
            return "win"

        if self.board.is_full():
            self.game_over = True
            return "draw"

        if self.board.should_check_draw():

            black_can_win = self.board.has_potential_win(Black,White)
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

        best_move = self.ai_coordinator.get_best_move(self.board)

        if best_move is None:

            if self.board.is_full():
                self.game_over = True
                return None, "draw"

            return None, "no_move_found"

        row, col = self.board._from_node(best_move)

        self.board.make_move(row, col, self.ai_player)

        result = self._update_game_state(
            row, col, self.ai_player
        )

        return (row, col), result

    def get_ai_statistics(self):

        return self.ai_coordinator.get_statistics(self.board)

    def get_board_evaluation(self):

        return self.ai_coordinator.get_board_evaluation(self.board)

    def get_board_state(self):

        return [
            row.copy()
            for row in self.board.matrix
        ]

    def get_game_status(self):

        return {
            "current_player": self.current_player,
            "human_player": self.human_player,
            "ai_player": self.ai_player,
            "game_over": self.game_over,
            "winner": self.winner
        }
    

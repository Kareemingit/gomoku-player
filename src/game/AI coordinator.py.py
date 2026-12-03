from typing import Optional

from src.constants import BLACK, WHITE


class AICoordinator:
    """
    Coordinates the interaction between SmartPlayer
    and GameCoordinator.
    """

    def __init__(self, game_coordinator, smart_player):

        if smart_player.player not in (BLACK, WHITE):
            raise ValueError("AI player must be BLACK or WHITE.")

        self.game_coordinator = game_coordinator
        self.smart_player = smart_player

    def is_ai_turn(self) -> bool:
        """
        Checks whether the game is running
        and it is the AI's turn.
        """

        if not self.game_coordinator.is_match_running():
            return False

        current_player = self.game_coordinator.get_current_player()

        return current_player == self.smart_player.player

    def play_turn(self) -> Optional[object]:
        """
        Executes one AI turn.

        Returns:
            MoveResult if the AI plays successfully
            or attempts to play.
            None if it is not the AI's turn
            or no move is available.
        """

        # Check whether it is the AI's turn.
        if not self.is_ai_turn():
            return None

        # Get the current board.
        board = self.game_coordinator.get_board()

        # Ask SmartPlayer to calculate the best move.
        best_move = self.smart_player.get_best_move(board)

        # Check if a move is available.
        if best_move is None:
            return None

        # Send the selected move to GameCoordinator.
        # GameCoordinator validates and applies the move.
        result = self.game_coordinator.apply_move(
            best_move,
            self.smart_player.player
        )

        return result
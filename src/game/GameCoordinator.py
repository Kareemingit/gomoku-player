from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Tuple
from src.constants import EMPTY, BLACK, WHITE
from src.game.Board import Board


class GameStatus(Enum):
    IN_PROGRESS = "IN_PROGRESS"
    BLACK_WON = "BLACK_WON"
    WHITE_WON = "WHITE_WON"
    DRAW = "DRAW"


@dataclass
class MoveResult:
    success: bool
    message: str
    move: Optional[int] = None
    player: Optional[int] = None
    status: GameStatus = GameStatus.IN_PROGRESS
    winner: Optional[int] = None
    next_player: Optional[int] = None


class GameCoordinator:
    def __init__(self, board_size: int = 15, starting_player: int = BLACK):
        self.board: Board = None
        self.current_player: int = starting_player
        self.status: GameStatus = GameStatus.IN_PROGRESS
        self.winner: Optional[int] = None
        self.move_history: List[Tuple[int, int]] = []  # [(player, node), ...]

        self.start_new_game(board_size, starting_player)

    # 1. يبدأ لعبة جديدة
    def start_new_game(self, board_size: int = 15, starting_player: int = BLACK):
        if starting_player not in (BLACK, WHITE):
            raise ValueError("GameCoordinator: starting_player must be BLACK or WHITE.")

        self.board = Board(board_size)
        self.current_player = starting_player
        self.status = GameStatus.IN_PROGRESS
        self.winner = None
        self.move_history.clear()

    # 2. يتابع الـ Board وحالة الـ match
    def get_board(self) -> Board:
        return self.board

    def get_match_state(self) -> dict:
        return {
            "board_size": self.board.size,
            "status": self.status.value,
            "current_player": self.current_player if self.is_match_running() else None,
            "winner": self.winner,
            "moves_count": len(self.move_history),
        }

    # 3. يعرف مين اللاعب اللي عليه الدور
    def get_current_player(self) -> int:
        return self.current_player

    # 5. يتأكد إن الـ match لسه شغال
    def is_match_running(self) -> bool:
        return self.status == GameStatus.IN_PROGRESS

    # 4. يتأكد إن الحركة قانونية (position & busy)
    def validate_move(self, node: int, player: Optional[int] = None) -> Tuple[bool, str]:
        if not self.is_match_running():
            return False, f"Match already ended with status: {self.status.value}"

        if player is not None and player != self.current_player:
            return False, f"Not player {player}'s turn. Current turn: {self.current_player}"

        if not isinstance(node, int) or not (0 <= node < self.board.size * self.board.size):
            return False, "Invalid position: node is out of board bounds."

        row, col = self.board._from_node(node)
        if self.board.matrix[row][col] != EMPTY:
            return False, "Invalid move: cell is already occupied (busy)."

        return True, "Valid move."

    # 6. يتابع الفوز والتعادل
    def _update_match_status(self, played_by: int):
        if self.board.has_winner(played_by):
            self.winner = played_by
            self.status = GameStatus.BLACK_WON if played_by == BLACK else GameStatus.WHITE_WON
        elif self.board.is_full():
            self.winner = None
            self.status = GameStatus.DRAW

    # 7. يحدد مين اللاعب التالي
    def _switch_turn(self):
        self.current_player = WHITE if self.current_player == BLACK else BLACK

    # 8. يحط الحركة في الـ Board (بعد التحقق وتحديث الحالة والدور)
    def apply_move(self, node: int, player: Optional[int] = None) -> MoveResult:
        is_valid, reason = self.validate_move(node, player)
        if not is_valid:
            return MoveResult(
                success=False,
                message=reason,
                move=node,
                player=player,
                status=self.status,
                winner=self.winner,
                next_player=self.current_player if self.is_match_running() else None,
            )

        played_by = self.current_player
        self.board.set_piece(node, played_by)
        self.move_history.append((played_by, node))

        self._update_match_status(played_by)

        if self.is_match_running():
            self._switch_turn()

        return MoveResult(
            success=True,
            message="Move applied successfully.",
            move=node,
            player=played_by,
            status=self.status,
            winner=self.winner,
            next_player=self.current_player if self.is_match_running() else None,
        )

    # دالة مساعدة لو الحركة جاية كـ (row, col) من UI أو API
    def apply_move_rc(self, row: int, col: int, player: Optional[int] = None) -> MoveResult:
        if not (0 <= row < self.board.size and 0 <= col < self.board.size):
            return MoveResult(
                success=False,
                message="Invalid position: (row, col) is out of board bounds.",
                player=player,
                status=self.status,
                winner=self.winner,
                next_player=self.current_player if self.is_match_running() else None,
            )

        node = self.board._to_node(row, col)
        return self.apply_move(node, player)
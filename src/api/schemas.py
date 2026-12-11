from typing import Literal, Optional
from pydantic import BaseModel, Field
from src.game.Constants import (
    Black,
    White,
    MIN_BOARD_SIZE,
    MAX_BOARD_SIZE,
    DEFAULT_BOARD_SIZE,
    MAX_SEARCH_DEPTH,
)


class NewGameRequest(BaseModel):
    board_size: int = Field(
        default=DEFAULT_BOARD_SIZE,
        ge=MIN_BOARD_SIZE,
        le=MAX_BOARD_SIZE,
        description="Board dimension n for an n x n Gomoku grid.",
    )
    depth: int = Field(
        default=2,
        ge=1,
        le=MAX_SEARCH_DEPTH,
        description="Search depth used in custom mode (1 to 5).",
    )
    human_player: Literal[1, 2] = Field(
        default=Black,
        description="1 for Black (moves first), 2 for White.",
    )
    heuristic_number: Literal[1, 2] = Field(
        default=2,
        description="1 for Sliding-Window Heuristic, 2 for Pattern Heuristic.",
    )
    use_alpha_beta: bool = Field(
        default=True,
        description="True for Minimax + Alpha-Beta Pruning, False for pure Minimax.",
    )
    allow_overline: bool = Field(
        default=False,
        description="False enforces exact-5 win (Standard Gomoku); True allows 6+.",
    )
    difficulty: Literal["easy", "medium", "hard", "adaptive", "custom"] = Field(
        default="custom",
        description="AI difficulty preset or dynamic adaptive difficulty.",
    )
    auto_play_ai_first: bool = Field(
        default=True,
        description="If human selects White, automatically play AI opening move.",
    )


class HumanMoveRequest(BaseModel):
    row: int = Field(..., ge=0)
    col: int = Field(..., ge=0)
    auto_reply: bool = Field(
        default=False,
        description="If True, immediately compute and apply AI reply in the same request.",
    )


class UpdateSettingsRequest(BaseModel):
    depth: Optional[int] = Field(default=None, ge=1, le=MAX_SEARCH_DEPTH)
    heuristic_number: Optional[Literal[1, 2]] = None
    use_alpha_beta: Optional[bool] = None
    difficulty: Optional[Literal["easy", "medium", "hard", "adaptive", "custom"]] = None
import math
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.game.Constants import (
    Black,
    White,
    MIN_BOARD_SIZE,
    MAX_BOARD_SIZE,
    DEFAULT_BOARD_SIZE,
    WIN_LENGTH,
    MAX_SEARCH_DEPTH,
    DIFFICULTY_LEVELS,
)
from src.game.GameCoordinator import GameCoordinator
from src.api.schemas import (
    NewGameRequest,
    HumanMoveRequest,
    UpdateSettingsRequest,
)


app = FastAPI(
    title="Intelligent Gomoku Player API",
    description=(
        "REST API for Gomoku powered strictly by Minimax, Alpha-Beta Pruning, "
        "Heuristic 1 (Sliding Window), and Heuristic 2 (Open/Closed Patterns)."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory active games store
GAMES: dict[str, GameCoordinator] = {}

WEB_UI_DIR = Path(__file__).resolve().parent.parent / "ui" / "web"
if WEB_UI_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_UI_DIR)), name="static")


def _clean_number(value):
    if isinstance(value, float) and (math.isinf(value) or math.isnan(value)):
        return None
    return value


def _build_payload(game_id: str, game: GameCoordinator, result: str = "ok", ai_move=None):
    stats = game.get_ai_statistics()
    stats["best_score"] = _clean_number(stats.get("best_score"))
    stats["thinking_time"] = round(float(stats.get("thinking_time", 0.0)), 6)

    cleaned_candidates = []
    for item in stats.get("candidate_scores", []):
        cleaned_candidates.append({
            "move": item["move"],
            "score": _clean_number(item["score"]),
        })
    stats["candidate_scores"] = cleaned_candidates

    return {
        "game_id": game_id,
        "result": result,
        "ai_move": list(ai_move) if ai_move is not None else None,
        "board": game.get_board_state(),
        "status": game.get_game_status(),
        "evaluation": game.get_board_evaluation(),
        "ai_statistics": stats,
        "move_history": game.move_history,
    }


def _get_game_or_404(game_id: str) -> GameCoordinator:
    game = GAMES.get(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game session not found.")
    return game


@app.get("/")
def serve_index():
    index_path = WEB_UI_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {
        "message": "Intelligent Gomoku Player API is running.",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "active_games": len(GAMES),
    }


@app.get("/api/config")
def get_config():
    return {
        "min_board_size": MIN_BOARD_SIZE,
        "max_board_size": MAX_BOARD_SIZE,
        "default_board_size": DEFAULT_BOARD_SIZE,
        "win_length": WIN_LENGTH,
        "max_search_depth": MAX_SEARCH_DEPTH,
        "difficulties": list(DIFFICULTY_LEVELS),
        "players": {"black": Black, "white": White},
        "heuristics": [
            {"id": 1, "name": "Heuristic 1 (Sliding Window)"},
            {"id": 2, "name": "Heuristic 2 (Open/Closed Patterns)"},
        ],
    }


@app.post("/api/game/new")
def create_new_game(request: NewGameRequest):
    try:
        game = GameCoordinator(
            board_size=request.board_size,
            depth=request.depth,
            human_player=request.human_player,
            heuristic_number=request.heuristic_number,
            use_alpha_beta=request.use_alpha_beta,
            allow_overline=request.allow_overline,
            difficulty=request.difficulty,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    game_id = uuid4().hex
    GAMES[game_id] = game

    ai_move = None
    result = "created"

    # Black always moves first in Gomoku
    if request.auto_play_ai_first and game.current_player == game.ai_player:
        ai_move, result = game.play_ai_turn()

    return _build_payload(game_id, game, result=result, ai_move=ai_move)


@app.get("/api/game/{game_id}/state")
def get_game_state(game_id: str):
    game = _get_game_or_404(game_id)
    return _build_payload(game_id, game, result="ok")


@app.post("/api/game/{game_id}/move")
def make_human_move(game_id: str, request: HumanMoveRequest):
    game = _get_game_or_404(game_id)

    result = game.play_human_turn(request.row, request.col)
    if result in ("invalid", "not_your_turn", "game_over"):
        raise HTTPException(status_code=400, detail=f"Move rejected: {result}")

    ai_move = None
    if request.auto_reply and result == "continue":
        ai_move, result = game.play_ai_turn()

    return _build_payload(game_id, game, result=result, ai_move=ai_move)


@app.post("/api/game/{game_id}/ai-move")
def make_ai_move(game_id: str):
    game = _get_game_or_404(game_id)

    ai_move, result = game.play_ai_turn()
    if result in ("not_ai_turn", "game_over", "no_move_found"):
        raise HTTPException(status_code=400, detail=f"AI turn rejected: {result}")

    return _build_payload(game_id, game, result=result, ai_move=ai_move)


@app.post("/api/game/{game_id}/undo")
def undo_move(game_id: str):
    game = _get_game_or_404(game_id)

    success = game.undo_last_turn()
    if not success:
        raise HTTPException(status_code=400, detail="No moves available to undo.")

    return _build_payload(game_id, game, result="undone")


@app.post("/api/game/{game_id}/settings")
def update_settings(game_id: str, request: UpdateSettingsRequest):
    game = _get_game_or_404(game_id)

    try:
        game.update_ai_settings(
            depth=request.depth,
            heuristic_number=request.heuristic_number,
            use_alpha_beta=request.use_alpha_beta,
            difficulty=request.difficulty,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return _build_payload(game_id, game, result="settings_updated")


@app.delete("/api/game/{game_id}")
def delete_game(game_id: str):
    _get_game_or_404(game_id)
    del GAMES[game_id]
    return {"status": "deleted", "game_id": game_id}
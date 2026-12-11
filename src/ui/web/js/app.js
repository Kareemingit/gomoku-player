let currentGameId = null;
let currentState = null;
let isBusy = false;

const boardSizeSelect = document.getElementById("boardSizeSelect");
const colorSelect = document.getElementById("colorSelect");
const overlineSelect = document.getElementById("overlineSelect");
const difficultySelect = document.getElementById("difficultySelect");
const algorithmSelect = document.getElementById("algorithmSelect");
const heuristicSelect = document.getElementById("heuristicSelect");
const depthSelect = document.getElementById("depthSelect");

const heuristicGroup = document.getElementById("heuristicGroup");
const depthGroup = document.getElementById("depthGroup");

const newGameBtn = document.getElementById("newGameBtn");
const applySettingsBtn = document.getElementById("applySettingsBtn");
const undoBtn = document.getElementById("undoBtn");

const statusBanner = document.getElementById("statusBanner");
const turnIndicator = document.getElementById("turnIndicator");
const moveCounter = document.getElementById("moveCounter");
const gomokuBoard = document.getElementById("gomokuBoard");

const statAlgorithm = document.getElementById("statAlgorithm");
const statHeuristic = document.getElementById("statHeuristic");
const statDepth = document.getElementById("statDepth");
const statTime = document.getElementById("statTime");
const statNodes = document.getElementById("statNodes");
const statCutoffs = document.getElementById("statCutoffs");
const statBestScore = document.getElementById("statBestScore");
const statAdaptiveLevel = document.getElementById("statAdaptiveLevel");
const statAdaptiveReason = document.getElementById("statAdaptiveReason");

const evalBlack = document.getElementById("evalBlack");
const evalWhite = document.getElementById("evalWhite");
const evalNet = document.getElementById("evalNet");
const candidatesList = document.getElementById("candidatesList");
const historyList = document.getElementById("historyList");

function playerLabel(playerCode) {
    if (playerCode === 1) {
        return "Black";
    }
    if (playerCode === 2) {
        return "White";
    }
    return "None";
}

function updateDifficultyControls() {
    const mode = difficultySelect.value;
    const isCustom = mode === "custom";

    heuristicSelect.disabled = !isCustom;
    depthSelect.disabled = !isCustom;

    if (isCustom) {
        heuristicGroup.classList.remove("is-disabled");
        depthGroup.classList.remove("is-disabled");
    } else {
        heuristicGroup.classList.add("is-disabled");
        depthGroup.classList.add("is-disabled");
    }
}

function setBusyState(busy, message) {
    isBusy = busy;
    newGameBtn.disabled = busy;
    applySettingsBtn.disabled = busy || !currentGameId;
    undoBtn.disabled = busy || !currentGameId;

    if (busy && message) {
        statusBanner.textContent = message;
        statusBanner.className = "status-banner thinking";
    }
}

function isWinningCoordinate(row, col, winningLine) {
    if (!winningLine || winningLine.length === 0) {
        return false;
    }

    for (let i = 0; i < winningLine.length; i += 1) {
        if (winningLine[i][0] === row && winningLine[i][1] === col) {
            return true;
        }
    }
    return false;
}

function renderBoard(state) {
    const board = state.board;
    const size = board.length;
    const status = state.status;
    const lastMove = status.last_move;
    const winningLine = status.winning_line;
    const canHumanClick = (
        !status.game_over
        && status.current_player === status.human_player
    );

    gomokuBoard.style.setProperty("--board-size", String(size));
    gomokuBoard.innerHTML = "";

    for (let row = 0; row < size; row += 1) {
        for (let col = 0; col < size; col += 1) {
            const cellValue = board[row][col];
            const cellDiv = document.createElement("div");
            cellDiv.className = "board-cell";
            cellDiv.title = "Row " + row + ", Col " + col;

            if (row === 0) {
                cellDiv.classList.add("first-row");
            }
            if (row === size - 1) {
                cellDiv.classList.add("last-row");
            }
            if (col === 0) {
                cellDiv.classList.add("first-col");
            }
            if (col === size - 1) {
                cellDiv.classList.add("last-col");
            }

            if (cellValue === 0) {
                if (canHumanClick) {
                    cellDiv.classList.add("empty-cell");
                    const ghost = document.createElement("div");
                    ghost.className = "hover-ghost";
                    if (status.human_player === 1) {
                        ghost.classList.add("ghost-black");
                    } else {
                        ghost.classList.add("ghost-white");
                    }
                    cellDiv.appendChild(ghost);
                }

                cellDiv.addEventListener("click", createCellClickHandler(row, col));
            } else {
                const stone = document.createElement("div");
                stone.className = "stone";

                if (cellValue === 1) {
                    stone.classList.add("stone-black");
                } else {
                    stone.classList.add("stone-white");
                }

                if (lastMove && lastMove[0] === row && lastMove[1] === col) {
                    stone.classList.add("stone-last");
                }

                if (isWinningCoordinate(row, col, winningLine)) {
                    stone.classList.add("stone-win");
                }

                cellDiv.appendChild(stone);
            }

            gomokuBoard.appendChild(cellDiv);
        }
    }
}

function createCellClickHandler(row, col) {
    return function () {
        handleHumanMove(row, col);
    };
}

function renderStatus(state) {
    const status = state.status;
    turnIndicator.textContent = "Turn: " + playerLabel(status.current_player);
    moveCounter.textContent = "Moves: " + status.moves_count;

    statusBanner.className = "status-banner";

    if (status.game_over) {
        if (status.winner === null) {
            statusBanner.textContent = "Game Over — It's a Draw!";
            statusBanner.classList.add("draw");
        } else if (status.winner === status.human_player) {
            statusBanner.textContent = "Game Over — You Win (" + playerLabel(status.winner) + ")!";
            statusBanner.classList.add("win-human");
        } else {
            statusBanner.textContent = "Game Over — AI Wins (" + playerLabel(status.winner) + ")!";
            statusBanner.classList.add("win-ai");
        }
    } else if (status.current_player === status.human_player) {
        statusBanner.textContent = "Your Turn (" + playerLabel(status.human_player) + ") — Click an intersection.";
    } else {
        statusBanner.textContent = "AI Turn (" + playerLabel(status.ai_player) + ")...";
    }
}

function renderTelemetry(state) {
    const stats = state.ai_statistics;
    const evaluation = state.evaluation;
    const history = state.move_history;

    if (stats.use_alpha_beta) {
        statAlgorithm.textContent = "Minimax + Alpha-Beta";
    } else {
        statAlgorithm.textContent = "Pure Minimax";
    }

    statHeuristic.textContent = "H" + stats.heuristic_number;
    statDepth.textContent = "Depth " + stats.depth;
    statTime.textContent = Number(stats.thinking_time).toFixed(4) + " s";
    statNodes.textContent = Number(stats.nodes_explored).toLocaleString();
    statCutoffs.textContent = Number(stats.alpha_beta_cutoffs).toLocaleString();

    if (stats.best_score === null || stats.best_score === undefined) {
        statBestScore.textContent = "-";
    } else {
        statBestScore.textContent = String(stats.best_score);
    }

    statAdaptiveLevel.textContent = String(stats.adaptive_level).toUpperCase();
    statAdaptiveReason.textContent = stats.adaptive_reason || "-";

    evalBlack.textContent = String(evaluation.black_score);
    evalWhite.textContent = String(evaluation.white_score);
    evalNet.textContent = String(evaluation.evaluation);

    // Candidate moves
    candidatesList.innerHTML = "";
    const candidates = stats.candidate_scores || [];
    if (candidates.length === 0) {
        candidatesList.innerHTML = '<p class="empty-msg">No AI move computed yet.</p>';
    } else {
        const limit = Math.min(candidates.length, 10);
        for (let i = 0; i < limit; i += 1) {
            const item = candidates[i];
            const rowEl = document.createElement("div");
            rowEl.className = "list-row";
            rowEl.innerHTML = (
                "<span>(" + item.move[0] + ", " + item.move[1] + ")</span>"
                + "<strong>Score: " + item.score + "</strong>"
            );
            candidatesList.appendChild(rowEl);
        }
    }

    // Move history (latest on top)
    historyList.innerHTML = "";
    if (!history || history.length === 0) {
        historyList.innerHTML = '<p class="empty-msg">No moves played yet.</p>';
    } else {
        for (let i = history.length - 1; i >= 0; i -= 1) {
            const entry = history[i];
            const rowEl = document.createElement("div");
            rowEl.className = "list-row";
            rowEl.innerHTML = (
                "<span>#" + entry.move_number + " " + playerLabel(entry.player) + "</span>"
                + "<strong>(" + entry.row + ", " + entry.col + ")</strong>"
            );
            historyList.appendChild(rowEl);
        }
    }
}

function renderAll(state) {
    currentState = state;
    renderBoard(state);
    renderStatus(state);
    renderTelemetry(state);
}

async function apiRequest(url, method, bodyObj) {
    const options = {
        method: method,
        headers: {
            "Content-Type": "application/json",
        },
    };

    if (bodyObj !== undefined && bodyObj !== null) {
        options.body = JSON.stringify(bodyObj);
    }

    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        const msg = data.detail || "API request failed.";
        throw new Error(msg);
    }

    return data;
}

async function startNewGame() {
    if (isBusy) {
        return;
    }

    const payload = {
        board_size: parseInt(boardSizeSelect.value, 10),
        depth: parseInt(depthSelect.value, 10),
        human_player: parseInt(colorSelect.value, 10),
        heuristic_number: parseInt(heuristicSelect.value, 10),
        use_alpha_beta: algorithmSelect.value === "true",
        allow_overline: overlineSelect.value === "true",
        difficulty: difficultySelect.value,
        auto_play_ai_first: true,
    };

    setBusyState(true, "Initializing game...");

    try {
        const data = await apiRequest("/api/game/new", "POST", payload);
        currentGameId = data.game_id;
        renderAll(data);
    } catch (error) {
        statusBanner.textContent = "Error: " + error.message;
        statusBanner.className = "status-banner win-ai";
    } finally {
        setBusyState(false);
    }
}

async function handleHumanMove(row, col) {
    if (isBusy || !currentGameId || !currentState) {
        return;
    }

    if (currentState.status.game_over) {
        return;
    }

    if (currentState.status.current_player !== currentState.status.human_player) {
        return;
    }

    setBusyState(true, "Applying your move...");

    try {
        const humanData = await apiRequest(
            "/api/game/" + currentGameId + "/move",
            "POST",
            { row: row, col: col, auto_reply: false }
        );
        renderAll(humanData);

        if (!humanData.status.game_over && humanData.status.current_player === humanData.status.ai_player) {
            setBusyState(true, "AI is thinking...");
            const aiData = await apiRequest(
                "/api/game/" + currentGameId + "/ai-move",
                "POST",
                null
            );
            renderAll(aiData);
        }
    } catch (error) {
        statusBanner.textContent = "Error: " + error.message;
        statusBanner.className = "status-banner win-ai";
    } finally {
        setBusyState(false);
    }
}

async function applySettingsLive() {
    if (isBusy || !currentGameId) {
        return;
    }

    const payload = {
        difficulty: difficultySelect.value,
        use_alpha_beta: algorithmSelect.value === "true",
        heuristic_number: parseInt(heuristicSelect.value, 10),
        depth: parseInt(depthSelect.value, 10),
    };

    setBusyState(true, "Updating AI settings...");

    try {
        const data = await apiRequest(
            "/api/game/" + currentGameId + "/settings",
            "POST",
            payload
        );
        renderAll(data);
        statusBanner.textContent = "AI settings updated for the next turn!";
    } catch (error) {
        statusBanner.textContent = "Error: " + error.message;
        statusBanner.className = "status-banner win-ai";
    } finally {
        setBusyState(false);
    }
}

async function handleUndo() {
    if (isBusy || !currentGameId) {
        return;
    }

    setBusyState(true, "Undoing last turn...");

    try {
        const data = await apiRequest(
            "/api/game/" + currentGameId + "/undo",
            "POST",
            null
        );
        renderAll(data);
    } catch (error) {
        statusBanner.textContent = error.message;
    } finally {
        setBusyState(false);
    }
}

difficultySelect.addEventListener("change", updateDifficultyControls);
newGameBtn.addEventListener("click", startNewGame);
applySettingsBtn.addEventListener("click", applySettingsLive);
undoBtn.addEventListener("click", handleUndo);

updateDifficultyControls();
startNewGame();
import inspect
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from src.game import Constants as C
from src.game.GameCoordinator import GameCoordinator


EMPTY = getattr(C, "Empty", getattr(C, "EMPTY", 0))
BLACK = getattr(C, "Black", getattr(C, "BLACK", 1))
WHITE = getattr(C, "White", getattr(C, "WHITE", 2))
MIN_BOARD_SIZE = getattr(C, "MIN_BOARD_SIZE", 5)
MAX_BOARD_SIZE = getattr(C, "MAX_BOARD_SIZE", 19)
MAX_SEARCH_DEPTH = getattr(C, "MAX_SEARCH_DEPTH", 5)


# Classic Warm Wood & Cream Palette (matches the Web GUI aesthetic)
THEME = {
    "bg_main": "#F5EBDD",
    "bg_panel": "#FBF5EC",
    "bg_card": "#F0E2CE",
    "bg_banner": "#3E2723",
    "fg_banner": "#FDF8F1",
    "board_wood": "#D9B382",
    "board_border": "#6D4C3D",
    "grid_line": "#4A2E1B",
    "text_dark": "#2C1B12",
    "text_muted": "#6D5447",
    "accent": "#8D5524",
    "accent_hover": "#73421B",
    "btn_secondary": "#C9B39B",
    "win_ring": "#1E8449",
    "last_move": "#C0392B",
}

DIFFICULTY_PRESETS = {
    "Easy": {"depth": 1, "heuristic": 1, "alpha_beta": True},
    "Medium": {"depth": 2, "heuristic": 2, "alpha_beta": True},
    "Hard": {"depth": 3, "heuristic": 2, "alpha_beta": True},
    "Adaptive": {"depth": 2, "heuristic": 2, "alpha_beta": True},
}


class GomokuTkinterUI:
    """Classic Wooden Desktop GUI for the Intelligent Gomoku Player."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Intelligent Gomoku Player — Minimax & Alpha-Beta (Tkinter)")
        self.root.configure(bg=THEME["bg_main"])
        self.root.minsize(1020, 700)

        self.canvas_size = 620
        self.margin = 34

        self.coordinator = None
        self.ai_thinking = False
        self.session_id = 0
        self.hover_cell = None
        self._syncing_controls = False

        self._configure_ttk_styles()
        self._build_layout()
        self.start_new_game()

    def _configure_ttk_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Wood.TCombobox",
            fieldbackground="#FFFDF9",
            background=THEME["bg_card"],
            foreground=THEME["text_dark"],
            arrowcolor=THEME["text_dark"],
        )

    def _build_layout(self):
        container = tk.Frame(self.root, bg=THEME["bg_main"], padx=14, pady=12)
        container.pack(fill=tk.BOTH, expand=True)

        # ==================== LEFT: BOARD AREA ====================
        left_frame = tk.Frame(container, bg=THEME["bg_main"])
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14), anchor="n")

        self.status_banner = tk.Label(
            left_frame,
            text="Ready to Play",
            font=("Segoe UI", 12, "bold"),
            fg=THEME["fg_banner"],
            bg=THEME["bg_banner"],
            pady=9,
            padx=12,
        )
        self.status_banner.pack(fill=tk.X, pady=(0, 10))

        board_outer = tk.Frame(
            left_frame,
            bg=THEME["board_border"],
            padx=6,
            pady=6,
        )
        board_outer.pack()

        self.canvas = tk.Canvas(
            board_outer,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=THEME["board_wood"],
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_board_click)
        self.canvas.bind("<Motion>", self._on_board_hover)
        self.canvas.bind("<Leave>", lambda _e: self._clear_hover())

        legend = tk.Label(
            left_frame,
            text="Click any intersection to place your stone  •  Red dot = Last move  •  Green ring = Winning line",
            font=("Segoe UI", 9),
            fg=THEME["text_muted"],
            bg=THEME["bg_main"],
            pady=6,
        )
        legend.pack(anchor="w")

        # ==================== RIGHT: CONTROLS & TELEMETRY ====================
        right_frame = tk.Frame(
            container,
            bg=THEME["bg_panel"],
            padx=14,
            pady=12,
            highlightthickness=1,
            highlightbackground="#D5C3AE",
        )
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- Section 1: Game Setup ---
        self._add_section_header(right_frame, "Game Setup")

        size_row = tk.Frame(right_frame, bg=THEME["bg_panel"])
        size_row.pack(fill=tk.X, pady=3)
        tk.Label(
            size_row,
            text="Board Size (5–19):",
            fg=THEME["text_dark"],
            bg=THEME["bg_panel"],
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT)
        self.size_var = tk.IntVar(value=15)
        tk.Spinbox(
            size_row,
            from_=MIN_BOARD_SIZE,
            to=MAX_BOARD_SIZE,
            textvariable=self.size_var,
            width=7,
            font=("Segoe UI", 10),
            bg="#FFFDF9",
            fg=THEME["text_dark"],
        ).pack(side=tk.RIGHT)

        self.human_color_var = tk.StringVar(value="Black (First)")
        self._add_labeled_combo(
            right_frame,
            "You Play As:",
            self.human_color_var,
            ["Black (First)", "White (Second)"],
        )

        self.exact_five_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            right_frame,
            text="Standard Exact-5 Rule (Overline Disabled)",
            variable=self.exact_five_var,
            fg=THEME["text_dark"],
            bg=THEME["bg_panel"],
            activebackground=THEME["bg_panel"],
            activeforeground=THEME["text_dark"],
            selectcolor="#FFFDF9",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(4, 6))

        btn_row = tk.Frame(right_frame, bg=THEME["bg_panel"])
        btn_row.pack(fill=tk.X, pady=(2, 8))

        tk.Button(
            btn_row,
            text="New Game",
            command=self.start_new_game,
            bg=THEME["accent"],
            fg="#FFFFFF",
            activebackground=THEME["accent_hover"],
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            pady=6,
            cursor="hand2",
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        tk.Button(
            btn_row,
            text="Undo Turn",
            command=self.undo_turn,
            bg=THEME["btn_secondary"],
            fg=THEME["text_dark"],
            activebackground="#B89F84",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            pady=6,
            cursor="hand2",
        ).pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        # --- Section 2: AI Engine (Live Settings) ---
        self._add_section_header(right_frame, "AI Engine & Live Settings")

        self.difficulty_var = tk.StringVar(value="Medium")
        diff_combo = self._add_labeled_combo(
            right_frame,
            "Difficulty:",
            self.difficulty_var,
            ["Easy", "Medium", "Hard", "Adaptive", "Custom"],
        )
        diff_combo.bind("<<ComboboxSelected>>", self._on_difficulty_selected)

        self.algo_var = tk.StringVar(value="Alpha-Beta Pruning")
        algo_combo = self._add_labeled_combo(
            right_frame,
            "Algorithm:",
            self.algo_var,
            ["Alpha-Beta Pruning", "Pure Minimax"],
        )
        algo_combo.bind("<<ComboboxSelected>>", self._on_manual_ai_change)

        self.heur_var = tk.StringVar(value="Heuristic 2 (Patterns)")
        heur_combo = self._add_labeled_combo(
            right_frame,
            "Heuristic:",
            self.heur_var,
            ["Heuristic 1 (Sliding Window)", "Heuristic 2 (Patterns)"],
        )
        heur_combo.bind("<<ComboboxSelected>>", self._on_manual_ai_change)

        depth_row = tk.Frame(right_frame, bg=THEME["bg_panel"])
        depth_row.pack(fill=tk.X, pady=3)
        tk.Label(
            depth_row,
            text=f"Search Depth (1–{MAX_SEARCH_DEPTH}):",
            fg=THEME["text_dark"],
            bg=THEME["bg_panel"],
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT)
        self.depth_var = tk.IntVar(value=2)
        depth_spin = tk.Spinbox(
            depth_row,
            from_=1,
            to=MAX_SEARCH_DEPTH,
            textvariable=self.depth_var,
            width=7,
            font=("Segoe UI", 10),
            bg="#FFFDF9",
            fg=THEME["text_dark"],
            command=self._on_manual_ai_change,
        )
        depth_spin.pack(side=tk.RIGHT)

        tk.Button(
            right_frame,
            text="Apply AI Settings Live (No Restart)",
            command=self.apply_live_settings,
            bg="#5D4037",
            fg="#FFFFFF",
            activebackground="#4E342E",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            pady=5,
            cursor="hand2",
        ).pack(fill=tk.X, pady=(6, 8))

        # --- Section 3: Live AI Telemetry ---
        self._add_section_header(right_frame, "Live AI Telemetry")

        telemetry_card = tk.Frame(
            right_frame,
            bg=THEME["bg_card"],
            padx=10,
            pady=8,
            highlightthickness=1,
            highlightbackground="#D5C3AE",
        )
        telemetry_card.pack(fill=tk.X, pady=(0, 8))

        self.stat_labels = {}
        stat_rows = [
            ("algorithm", "Algorithm:"),
            ("heuristic", "Heuristic:"),
            ("depth", "Effective Depth:"),
            ("adaptive", "Adaptive Status:"),
            ("last_move", "AI Last Move:"),
            ("thinking_time", "Thinking Time:"),
            ("nodes", "Nodes Explored:"),
            ("cutoffs", "Alpha-Beta Cutoffs:"),
            ("best_score", "Best Move Score:"),
            ("board_eval", "Board Eval (B − W):"),
        ]
        for key, label_text in stat_rows:
            row = tk.Frame(telemetry_card, bg=THEME["bg_card"])
            row.pack(fill=tk.X, pady=1.5)
            tk.Label(
                row,
                text=label_text,
                fg=THEME["text_muted"],
                bg=THEME["bg_card"],
                font=("Segoe UI", 9),
            ).pack(side=tk.LEFT)
            val = tk.Label(
                row,
                text="—",
                fg=THEME["text_dark"],
                bg=THEME["bg_card"],
                font=("Segoe UI", 9, "bold"),
            )
            val.pack(side=tk.RIGHT)
            self.stat_labels[key] = val

        # --- Section 4: Move History ---
        self._add_section_header(right_frame, "Move History")
        hist_frame = tk.Frame(right_frame, bg=THEME["bg_panel"])
        hist_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(hist_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_list = tk.Listbox(
            hist_frame,
            height=6,
            bg="#FFFDF9",
            fg=THEME["text_dark"],
            font=("Consolas", 9),
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground="#D5C3AE",
            yscrollcommand=scrollbar.set,
        )
        self.history_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_list.yview)

    def _add_section_header(self, parent, title):
        lbl = tk.Label(
            parent,
            text=title,
            font=("Segoe UI", 10, "bold"),
            fg=THEME["accent"],
            bg=THEME["bg_panel"],
        )
        lbl.pack(anchor="w", pady=(6, 4))

    def _add_labeled_combo(self, parent, label_text, var, values):
        row = tk.Frame(parent, bg=THEME["bg_panel"])
        row.pack(fill=tk.X, pady=3)
        tk.Label(
            row,
            text=label_text,
            fg=THEME["text_dark"],
            bg=THEME["bg_panel"],
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=(0, 8))
        combo = ttk.Combobox(
            row,
            textvariable=var,
            values=values,
            state="readonly",
            width=23,
            style="Wood.TCombobox",
        )
        combo.pack(side=tk.RIGHT)
        return combo

    def _on_difficulty_selected(self, _event=None):
        selected = self.difficulty_var.get()
        preset = DIFFICULTY_PRESETS.get(selected)
        if not preset:
            return
        self._syncing_controls = True
        try:
            self.depth_var.set(preset["depth"])
            self.heur_var.set(
                "Heuristic 1 (Sliding Window)"
                if preset["heuristic"] == 1
                else "Heuristic 2 (Patterns)"
            )
            self.algo_var.set(
                "Alpha-Beta Pruning" if preset["alpha_beta"] else "Pure Minimax"
            )
        finally:
            self._syncing_controls = False

    def _on_manual_ai_change(self, _event=None):
        if not self._syncing_controls:
            self.difficulty_var.set("Custom")

    def _read_ai_controls(self):
        try:
            depth = int(self.depth_var.get())
        except (ValueError, tk.TclError):
            depth = 2
            self.depth_var.set(2)
        depth = max(1, min(MAX_SEARCH_DEPTH, depth))
        self.depth_var.set(depth)

        difficulty = self.difficulty_var.get().lower()
        use_alpha_beta = "Alpha-Beta" in self.algo_var.get()
        heuristic_number = 1 if "1" in self.heur_var.get() else 2
        return depth, difficulty, use_alpha_beta, heuristic_number

    def _build_coordinator(
        self,
        board_size,
        depth,
        human_player,
        heuristic_number,
        use_alpha_beta,
        difficulty,
        allow_overline,
    ):
        sig = inspect.signature(GameCoordinator.__init__)
        params = sig.parameters
        kwargs = {
            "board_size": board_size,
            "depth": depth,
            "human_player": human_player,
            "heuristic_number": heuristic_number,
            "use_alpha_beta": use_alpha_beta,
        }
        if "allow_overline" in params:
            kwargs["allow_overline"] = allow_overline
        elif "exact_five" in params:
            kwargs["exact_five"] = not allow_overline

        if "difficulty" in params:
            kwargs["difficulty"] = difficulty
        elif "adaptive" in params:
            kwargs["adaptive"] = (difficulty == "adaptive")

        return GameCoordinator(**kwargs)

    def start_new_game(self):
        self.session_id += 1
        self.ai_thinking = False
        self.hover_cell = None

        try:
            board_size = int(self.size_var.get())
        except (ValueError, tk.TclError):
            board_size = 15
            self.size_var.set(15)

        if not (MIN_BOARD_SIZE <= board_size <= MAX_BOARD_SIZE):
            messagebox.showwarning(
                "Invalid Board Size",
                f"Board size must be between {MIN_BOARD_SIZE} and {MAX_BOARD_SIZE}.",
            )
            return

        depth, difficulty, use_alpha_beta, heuristic_number = self._read_ai_controls()
        human_player = BLACK if "Black" in self.human_color_var.get() else WHITE
        allow_overline = not self.exact_five_var.get()

        self.coordinator = self._build_coordinator(
            board_size=board_size,
            depth=depth,
            human_player=human_player,
            heuristic_number=heuristic_number,
            use_alpha_beta=use_alpha_beta,
            difficulty=difficulty,
            allow_overline=allow_overline,
        )

        self._reset_telemetry()
        self._refresh_history()
        self._draw_board()
        self._update_banner()

        if self.coordinator.current_player == self.coordinator.ai_player:
            self._trigger_ai_move()

    def apply_live_settings(self):
        if self.coordinator is None or self.ai_thinking:
            return

        depth, difficulty, use_alpha_beta, heuristic_number = self._read_ai_controls()
        if hasattr(self.coordinator, "update_ai_settings"):
            sig = inspect.signature(self.coordinator.update_ai_settings)
            kwargs = {}
            if "depth" in sig.parameters:
                kwargs["depth"] = depth
            if "heuristic_number" in sig.parameters:
                kwargs["heuristic_number"] = heuristic_number
            if "use_alpha_beta" in sig.parameters:
                kwargs["use_alpha_beta"] = use_alpha_beta
            if "difficulty" in sig.parameters:
                kwargs["difficulty"] = difficulty
            self.coordinator.update_ai_settings(**kwargs)
            self._update_telemetry(None)
            self.status_banner.config(
                text=f"AI Settings Updated Live ({difficulty.title()}, D={depth}, H{heuristic_number})",
                bg="#5D4037",
                fg="#FDF8F1",
            )
            self.root.after(1400, self._update_banner)
        else:
            messagebox.showinfo(
                "Restart Required",
                "Click 'New Game' to apply these AI settings.",
            )

    def undo_turn(self):
        if self.coordinator is None or self.ai_thinking:
            return
        undo_fn = getattr(
            self.coordinator,
            "undo_last_turn",
            getattr(self.coordinator, "undo_turn", None),
        )
        if undo_fn is not None and undo_fn():
            self._draw_board()
            self._refresh_history()
            self._update_telemetry(None)
            self._update_banner()

    # ==================== BOARD COORDINATES & INTERACTION ====================
    def _cell_spacing(self):
        size = self.coordinator.board.size
        return (self.canvas_size - 2 * self.margin) / max(1, size - 1)

    def _pixel_to_cell(self, x, y):
        step = self._cell_spacing()
        col = round((x - self.margin) / step)
        row = round((y - self.margin) / step)
        size = self.coordinator.board.size
        if 0 <= row < size and 0 <= col < size:
            return row, col
        return None

    def _on_board_hover(self, event):
        if self.coordinator is None or self.coordinator.game_over or self.ai_thinking:
            return
        cell = self._pixel_to_cell(event.x, event.y)
        if cell != self.hover_cell:
            self.hover_cell = cell
            self._draw_board()

    def _clear_hover(self):
        if self.hover_cell is not None:
            self.hover_cell = None
            self._draw_board()

    def _on_board_click(self, event):
        if self.coordinator is None or self.coordinator.game_over or self.ai_thinking:
            return

        cell = self._pixel_to_cell(event.x, event.y)
        if cell is None:
            return

        row, col = cell
        result = self.coordinator.play_human_turn(row, col)
        if result in ("invalid", "not_your_turn", "game_over"):
            return

        self.hover_cell = None
        self._draw_board()
        self._refresh_history()
        self._update_banner()

        if result == "continue":
            self._trigger_ai_move()
        else:
            self._update_telemetry(None)
            self._announce_game_over(result)

    def _trigger_ai_move(self):
        if self.coordinator is None or self.coordinator.game_over or self.ai_thinking:
            return

        self.ai_thinking = True
        current_session = self.session_id
        self._update_banner()

        def worker():
            move, result = self.coordinator.play_ai_turn()
            self.root.after(0, lambda: self._on_ai_done(current_session, move, result))

        threading.Thread(target=worker, daemon=True).start()

    def _on_ai_done(self, session_id, move, result):
        if session_id != self.session_id:
            return

        self.ai_thinking = False
        self._draw_board()
        self._refresh_history()
        self._update_telemetry(move)
        self._update_banner()

        if result in ("win", "draw"):
            self._announce_game_over(result)

    def _announce_game_over(self, result):
        if result == "draw":
            messagebox.showinfo("Game Over", "The match ended in a Draw!")
        else:
            winner_name = "Black" if self.coordinator.winner == BLACK else "White"
            who = "You" if self.coordinator.winner == self.coordinator.human_player else "AI"
            messagebox.showinfo("Game Over", f"{winner_name} ({who}) Wins!")

    # ==================== RENDERING & TELEMETRY ====================
    def _update_banner(self):
        if self.coordinator is None:
            return
        status = self.coordinator.get_game_status()
        move_count = status.get("move_count", len(self.coordinator.move_history))

        if status.get("game_over"):
            winner = status.get("winner")
            if winner == BLACK:
                text, bg, fg = f"Game Over — Black Wins! (Moves: {move_count})", "#1E8449", "#FFFFFF"
            elif winner == WHITE:
                text, bg, fg = f"Game Over — White Wins! (Moves: {move_count})", "#B9770E", "#FFFFFF"
            else:
                text, bg, fg = f"Game Over — Draw! (Moves: {move_count})", "#2E86C1", "#FFFFFF"
        elif self.ai_thinking:
            turn = "Black" if status.get("current_player") == BLACK else "White"
            text, bg, fg = f"AI ({turn}) is thinking...", "#922B21", "#FFFFFF"
        else:
            turn = "Black" if status.get("current_player") == BLACK else "White"
            who = "Your Turn" if status.get("current_player") == status.get("human_player") else "AI Turn"
            rule_txt = "Exact-5" if self.exact_five_var.get() else "Freestyle 5+"
            text = f"{who} ({turn})   |   Moves: {move_count}   |   Rule: {rule_txt}"
            bg, fg = THEME["bg_banner"], THEME["fg_banner"]

        self.status_banner.config(text=text, bg=bg, fg=fg)

    def _reset_telemetry(self):
        for lbl in self.stat_labels.values():
            lbl.config(text="—")
        if self.coordinator is not None:
            self._update_telemetry(None)

    def _update_telemetry(self, ai_move):
        if self.coordinator is None:
            return

        stats = self.coordinator.get_ai_statistics()
        board_eval = self.coordinator.get_board_evaluation()

        use_ab = stats.get("use_alpha_beta", True)
        algo_txt = stats.get("algorithm") or ("Alpha-Beta Pruning" if use_ab else "Pure Minimax")

        h_num = stats.get("heuristic_number", stats.get("heuristic", 2))
        heur_txt = stats.get("heuristic_name") or f"Heuristic {h_num}"

        depth_txt = str(stats.get("depth", "—"))

        diff = str(stats.get("difficulty", self.difficulty_var.get())).lower()
        adaptive_lvl = stats.get("adaptive_level")
        if diff == "adaptive" or stats.get("adaptive"):
            adaptive_txt = f"Active ({adaptive_lvl.title()})" if adaptive_lvl else "Active"
        else:
            adaptive_txt = f"Off ({diff.title()})"

        t_sec = stats.get("thinking_time", 0.0) or 0.0
        t_ms = t_sec * 1000.0
        time_txt = f"{t_ms:.1f} ms" if t_ms < 1000 else f"{t_sec:.2f} s"

        nodes = stats.get("nodes_explored", 0) or 0
        cutoffs = stats.get("alpha_beta_cutoffs", 0) or 0
        best_score = stats.get("best_score")

        eval_val = board_eval.get("evaluation", board_eval.get("net_score", 0.0))
        b_score = board_eval.get("black_score", 0.0)
        w_score = board_eval.get("white_score", 0.0)

        self.stat_labels["algorithm"].config(text=algo_txt)
        self.stat_labels["heuristic"].config(text=str(heur_txt))
        self.stat_labels["depth"].config(text=depth_txt)
        self.stat_labels["adaptive"].config(text=adaptive_txt)
        if ai_move is not None:
            self.stat_labels["last_move"].config(text=f"({ai_move[0]}, {ai_move[1]})")
        self.stat_labels["thinking_time"].config(text=time_txt if nodes > 0 or t_sec > 0 else "—")
        self.stat_labels["nodes"].config(text=f"{nodes:,}" if nodes > 0 else "—")
        self.stat_labels["cutoffs"].config(text=f"{cutoffs:,}" if nodes > 0 else "—")
        self.stat_labels["best_score"].config(
            text=f"{best_score:,.1f}" if best_score is not None else "—"
        )
        self.stat_labels["board_eval"].config(
            text=f"{eval_val:+.1f}  (B:{b_score:.0f} | W:{w_score:.0f})"
        )

    def _refresh_history(self):
        self.history_list.delete(0, tk.END)
        if self.coordinator is None:
            return
        for idx, item in enumerate(self.coordinator.move_history, start=1):
            if isinstance(item, dict):
                r = item.get("row")
                c = item.get("col")
                p = item.get("player")
            else:
                r, c, p = item[0], item[1], item[2]
            color_name = "Black" if p in (BLACK, "black", "Black") else "White"
            self.history_list.insert(tk.END, f"#{idx:02d}  {color_name:<5} -> ({r}, {c})")
        if self.history_list.size() > 0:
            self.history_list.see(tk.END)

    def _extract_last_move(self, status):
        lm = status.get("last_move")
        if lm is None and self.coordinator.move_history:
            lm = self.coordinator.move_history[-1]
        if lm is None:
            return None
        if isinstance(lm, dict):
            return (lm.get("row"), lm.get("col"))
        return (lm[0], lm[1])

    def _extract_winning_set(self, status):
        raw = (
            status.get("winning_line")
            or status.get("winning_cells")
            or getattr(self.coordinator, "winning_line", None)
            or []
        )
        win_set = set()
        for cell in raw:
            if isinstance(cell, dict):
                win_set.add((cell.get("row"), cell.get("col")))
            else:
                win_set.add((cell[0], cell[1]))
        return win_set

    def _draw_board(self):
        self.canvas.delete("all")
        if self.coordinator is None:
            return

        board = self.coordinator.board
        size = board.size
        step = self._cell_spacing()
        m = self.margin

        for i in range(size):
            pos = m + i * step
            self.canvas.create_line(m, pos, self.canvas_size - m, pos, fill=THEME["grid_line"], width=1.2)
            self.canvas.create_line(pos, m, pos, self.canvas_size - m, fill=THEME["grid_line"], width=1.2)
            self.canvas.create_text(m - 17, pos, text=str(i), fill=THEME["grid_line"], font=("Segoe UI", 8, "bold"))
            self.canvas.create_text(pos, m - 17, text=str(i), fill=THEME["grid_line"], font=("Segoe UI", 8, "bold"))

        star_points = []
        if size == 9:
            star_points = [(2, 2), (2, 6), (4, 4), (6, 2), (6, 6)]
        elif size == 13:
            star_points = [(3, 3), (3, 9), (6, 6), (9, 3), (9, 9)]
        elif size == 15:
            star_points = [(3, 3), (3, 11), (7, 7), (11, 3), (11, 11)]
        elif size == 19:
            star_points = [
                (3, 3), (3, 9), (3, 15),
                (9, 3), (9, 9), (9, 15),
                (15, 3), (15, 9), (15, 15),
            ]
        elif size % 2 == 1:
            star_points = [(size // 2, size // 2)]

        for r, c in star_points:
            cx, cy = m + c * step, m + r * step
            self.canvas.create_oval(cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5, fill=THEME["grid_line"], outline="")

        radius = min(step * 0.43, 21)

        if self.hover_cell is not None:
            hr, hc = self.hover_cell
            if board.is_valid_move(hr, hc):
                cx, cy = m + hc * step, m + hr * step
                outline = "#1A1A1A" if self.coordinator.human_player == BLACK else "#FFFFFF"
                self.canvas.create_oval(
                    cx - radius, cy - radius, cx + radius, cy + radius,
                    outline=outline, width=2, dash=(3, 3),
                )

        status = self.coordinator.get_game_status()
        last_move = self._extract_last_move(status)
        winning_set = self._extract_winning_set(status)

        for r in range(size):
            for c in range(size):
                cell = board.matrix[r][c]
                if cell == EMPTY:
                    continue
                cx, cy = m + c * step, m + r * step

                # Soft shadow
                self.canvas.create_oval(
                    cx - radius + 2, cy - radius + 2, cx + radius + 2, cy + radius + 2,
                    fill="#9C7A54", outline="",
                )

                if cell == BLACK:
                    self.canvas.create_oval(
                        cx - radius, cy - radius, cx + radius, cy + radius,
                        fill="#1F1B18", outline="#000000", width=1.4,
                    )
                    self.canvas.create_oval(
                        cx - radius * 0.55, cy - radius * 0.55,
                        cx - radius * 0.15, cy - radius * 0.15,
                        fill="#595048", outline="",
                    )
                else:
                    self.canvas.create_oval(
                        cx - radius, cy - radius, cx + radius, cy + radius,
                        fill="#FAF8F5", outline="#7F7064", width=1.4,
                    )

                if last_move == (r, c):
                    self.canvas.create_oval(
                        cx - 4, cy - 4, cx + 4, cy + 4,
                        fill=THEME["last_move"], outline="#FFFFFF", width=1,
                    )

                if (r, c) in winning_set:
                    self.canvas.create_oval(
                        cx - radius - 2.5, cy - radius - 2.5,
                        cx + radius + 2.5, cy + radius + 2.5,
                        outline=THEME["win_ring"], width=3,
                    )


def run_tkinter_gui():
    root = tk.Tk()
    GomokuTkinterUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_tkinter_gui()
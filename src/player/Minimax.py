import time
import math
from src.game.Constants import Black, White, Empty, WIN_SCORE, MAX_SEARCH_DEPTH
from src.game.Board import Board
from src.player.Heuristic import Heuristic


class Minimax:

    def __init__(self, player: int, depth: int, heuristic: Heuristic , use_alpha_beta:bool = True):


        if player not in (Black, White):
            raise ValueError("Player must be BLACK or WHITE.")

        if not 1 <= depth <= MAX_SEARCH_DEPTH:
            raise ValueError(f"Search depth must be between 1 and {MAX_SEARCH_DEPTH}.")

        self.player = player
        self.opponent = White if player == Black else Black

        self.depth = depth
        self.heuristic = heuristic
        self.use_alpha_beta = use_alpha_beta

        self.nodes_explored = 0
        self.alpha_beta_cutoffs = 0
        self.candidate_scores = []
        self.thinking_time = 0
        self.best_score = None

    def _get_center_moves(self, board: Board):

        size = board.size
        center = size // 2

        if size % 2 == 1:
            return [board._to_node(center, center)]

        return[
            board._to_node(center - 1, center - 1),
            board._to_node(center - 1, center),
            board._to_node(center, center - 1),
            board._to_node(center, center)

        ]

    def _get_nearby_moves(self, board: Board, distance = 1):

        candidates = set()

        for node in board.non_empty_nodes:
            row, col = board._from_node(node)

            for dr in range(-distance, distance + 1):
                for dc in range(-distance, distance +1):

                    if dr == 0 and dc == 0:
                        continue

                    new_row = row + dr
                    new_col = col + dc

                    if not (0 <= new_row < board.size and 
                            0 <= new_col < board.size):
                        continue

                    new_node = board._to_node(new_row, new_col)

                    if new_node in board.empty_nodes:
                        candidates.add(new_node)

        return list(candidates)

    def _would_win(self, board: Board, node: int , player: int) -> bool:
        row, col = board._from_node(node)

        if not board.make_move(row, col , player):
            return False

        try:
            return board.check_win(row, col, player)

        finally:
            board.undo_move(row, col)

    def _get_winning_moves(self, board: Board, player: int , candidate_nodes=None):

        if candidate_nodes is None:
            candidate_nodes = self._get_nearby_moves(board, distance=1)


        winning_moves = []

        for node in candidate_nodes:

            if self._would_win(board, node, player):
                winning_moves.append(node)

        return winning_moves

    def get_candidate_moves(self, board: Board, player: int):

        #case 1: Empty board

        if len(board.non_empty_nodes) == 0:
            return self._get_center_moves(board)

        # Generate nearby positions
        candidate_moves = self._get_nearby_moves(board, distance=1)

        # case 2: can teh current player win immediately?
        winning_moves = self._get_winning_moves(
            board, player, candidate_moves
        )

        if winning_moves:
            return winning_moves

        #case 3: can the opponent win immediately?
        opponent = White if player == Black else Black

        opponent_winning_moves = self._get_winning_moves(
            board, opponent, candidate_moves
        )

        if opponent_winning_moves:
            return opponent_winning_moves

        # case 4 : No immediate win or threat

        return candidate_moves

    def _order_moves(self, board: Board, candidate_moves: list[int], player: int):

        scored_moves = []

        for move in candidate_moves:

            row, col = board._from_node(move)

            # if not board.make_move(row, col , player):
            #     continue

            if not board.make_move(row,col,player):
                print("MOVE REJECTED:", move,(row,col))
                continue

            try: 
                score = self.heuristic.evaluate(board)

            finally:
                board.undo_move(row, col)

            scored_moves.append((score, move))

        scored_moves.sort(
            key=lambda item: item[0],
            reverse=(player == Black)
        )

        return [move for score, move in scored_moves]


    def _get_terminal_score(self, board: Board, last_move, last_player):

        if last_move is not None:

            row, col = board._from_node(last_move)

            if board.check_win(row, col, last_player):

                if last_player == Black:
                    return WIN_SCORE

                return -WIN_SCORE

            if board.is_full():
                return 0

            if board.should_check_draw():
                black_can_win = board.has_potential_win(Black, White)
                white_can_win = board.has_potential_win(White, Black)

                if not black_can_win and not white_can_win:
                    return 0

                
            return None


    def _minimax(
            self,
            board: Board,
            depth: int,
            alpha: float,
            beta: float,
            maximizing_player: bool,
            last_move=None,
            last_player=None
    ) -> float:

        self.nodes_explored += 1

        #1. Check terminal state
        terminal_score = self._get_terminal_score(
            board, last_move, last_player
        )

        if terminal_score is not None:
            return terminal_score

        #2. check search depth 
        if depth == 0:
            return self.heuristic.evaluate(board)

        #3.Determine whose turn it is 

        current_player = Black if maximizing_player else White

        #4. Generate and order candidate moves
        candidate_moves = self.get_candidate_moves(
            board, current_player
        )

        if not candidate_moves:
            candidate_moves = list(board.empty_nodes)

        candidate_moves = self._order_moves(
            board, candidate_moves, current_player
        )


        #5.maximizing player (Black)
        if maximizing_player:

            max_value = float('-inf')

            for move in candidate_moves:

                row, col = board._from_node(move)

                board.make_move(row, col, current_player)

                try:
                    value = self._minimax(
                        board,
                        depth -1,
                        alpha,
                        beta,
                        False,
                        move,
                        current_player
                    )

                finally:
                    board.undo_move(row, col)

                max_value = max(max_value, value)
                alpha = max(alpha, max_value)

                if self.use_alpha_beta and alpha >= beta:
                    self.alpha_beta_cutoffs += 1
                    break

            return max_value

        #6. Minimizing player (white)

        else: 

            min_value = float('inf')

            for move in candidate_moves:
                row, col = board._from_node(move)

                board.make_move(row, col, current_player)

                try:
                    value = self._minimax(
                        board,
                        depth -1,
                        alpha,
                        beta,
                        True,
                        move,
                        current_player
                    )

                finally:
                    board.undo_move(row, col)

                min_value = min(min_value, value)
                beta = min(beta, min_value)

                if self.use_alpha_beta and alpha >= beta:
                    self.alpha_beta_cutoffs += 1
                    break

            return min_value


    def get_best_move(self, board: Board):


        # reset stats for the new decision
        self.nodes_explored = 0
        self.alpha_beta_cutoffs = 0
        self.candidate_scores = []
        self.best_score = None

        #start measuring thinking time
        start_time = time.perf_counter()


        candidate_moves = self.get_candidate_moves(
            board, self.player
        )

        # temp tttttttttttemmmmmmmmmmmp
        print("Empty nodes:", len(board.empty_nodes))
        print("Occupied nodes:", len(board.non_empty_nodes))
        print("Candidate moves:", len(candidate_moves))
        print("Board full:", board.is_full())

        # if not candidate_moves:
        #     return None

        # candidate_moves = self._order_moves(
        #     board, candidate_moves, self.player
        # )

        if not candidate_moves:
            candidate_moves = list(board.empty_nodes)

        if not candidate_moves:
            self.thinking_time = time.perf_counter() - start_time
            return None

        candidate_moves = self._order_moves(
            board, candidate_moves, self.player
        )

        #ttttttttttteeeeeemmmmp temp

        print("Candidates after ordering:" , candidate_moves)


        best_move = None

        alpha = float('-inf')
        beta = float('inf')

        if self.player == Black:

            best_score = float('-inf')

            for move in candidate_moves:

                row, col = board._from_node(move)

                board.make_move(row, col, Black)

                try:
                    score = self._minimax(
                        board,
                        self.depth-1,
                        alpha,
                        beta,
                        False,
                        move,
                        Black
                    )

                finally:
                    board.undo_move(row, col)



                self.candidate_scores.append((move, score))

                if best_move is None or score > best_score:
                    best_score = score
                    best_move = move

                alpha = max(alpha, best_score)


        else:

            best_score = float('inf')

            for move in candidate_moves:

                row, col = board._from_node(move)

                board.make_move(row, col, White)

                try:
                    score = self._minimax(
                        board,
                        self.depth - 1,
                        alpha,
                        beta,
                        True,
                        move,
                        White
                    )

                finally:
                    board.undo_move(row, col)

                self.candidate_scores.append((move, score))

                if best_move is None or score < best_score:
                    best_score = score
                    best_move = move

                beta = min(beta, best_score)
        self.best_score = best_score
        self.thinking_time = time.perf_counter() - start_time
        return best_move

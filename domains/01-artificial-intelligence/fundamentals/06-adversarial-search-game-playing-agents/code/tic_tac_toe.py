"""Deterministic 3x3 Tic-Tac-Toe implementation for AI-006 Adversarial Search Lab.

Players:
    'X' = MAX player (terminal win = +1.0)
    'O' = MIN player (terminal win = -1.0)
    Draw = 0.0
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .game import ZeroSumGame

WIN_LINES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # cols
    (0, 4, 8), (2, 4, 6),             # diagonals
)

CENTER_CORNERS_EDGES: tuple[int, ...] = (4, 0, 2, 6, 8, 1, 3, 5, 7)


@dataclass(frozen=True)
class TicTacToeState:
    """Immutable, validated 3x3 Tic-Tac-Toe board state."""

    board: tuple[str, ...]
    turn: str = "X"

    def __post_init__(self) -> None:
        if len(self.board) != 9:
            raise ValueError(f"Tic-Tac-Toe board must have 9 cells, got {len(self.board)}.")
        for cell in self.board:
            if cell not in ("X", "O", "."):
                raise ValueError(f"Invalid board cell {cell!r}; expected 'X', 'O', or '.'.")
        if self.turn not in ("X", "O"):
            raise ValueError(f"Invalid turn {self.turn!r}; expected 'X' or 'O'.")

    @classmethod
    def from_string(cls, board_str: str, turn: str = "X") -> TicTacToeState:
        cleaned = "".join(ch for ch in board_str if not ch.isspace())
        if len(cleaned) != 9:
            raise ValueError(f"Expected 9 non-whitespace board characters, got {len(cleaned)}.")
        return cls(board=tuple(cleaned), turn=turn)

    def render(self) -> str:
        rows = [
            f"  {' | '.join(self.board[i : i + 3])}"
            for i in (0, 3, 6)
        ]
        return "\n  ---------\n".join(rows)


def order_natural(actions: Sequence[int]) -> list[int]:
    return sorted(actions)


def order_center_corners_edges(actions: Sequence[int]) -> list[int]:
    rank = {pos: idx for idx, pos in enumerate(CENTER_CORNERS_EDGES)}
    return sorted(actions, key=lambda a: rank[a])


def order_reverse(actions: Sequence[int]) -> list[int]:
    return sorted(actions, reverse=True)


MOVE_ORDERINGS: dict[str, Callable[[Sequence[int]], list[int]]] = {
    "natural": order_natural,
    "center_corners_edges": order_center_corners_edges,
    "reverse": order_reverse,
}


class TicTacToeGame(ZeroSumGame[TicTacToeState, int]):
    """Zero-sum 3x3 Tic-Tac-Toe game with exact terminal utility and bounded heuristic."""

    @property
    def initial_state(self) -> TicTacToeState:
        return TicTacToeState(board=(".",) * 9, turn="X")

    def is_maximizing_turn(self, state: TicTacToeState) -> bool:
        return state.turn == "X"

    def winner(self, state: TicTacToeState) -> str | None:
        b = state.board
        for i, j, k in WIN_LINES:
            if b[i] != "." and b[i] == b[j] == b[k]:
                return b[i]
        return None

    def is_terminal(self, state: TicTacToeState) -> bool:
        return self.winner(state) is not None or ("." not in state.board)

    def legal_actions(self, state: TicTacToeState) -> Sequence[int]:
        if self.is_terminal(state):
            return ()
        return tuple(idx for idx, cell in enumerate(state.board) if cell == ".")

    def apply_action(self, state: TicTacToeState, action: int) -> TicTacToeState:
        if self.is_terminal(state):
            raise ValueError("Cannot apply an action to a terminal state.")
        if isinstance(action, bool) or not isinstance(action, int) or not (0 <= action < 9):
            raise ValueError(f"Action must be an integer in 0..8, got {action!r}.")
        if state.board[action] != ".":
            raise ValueError(f"Illegal move: square {action} is already occupied by {state.board[action]!r}.")
        nxt = list(state.board)
        nxt[action] = state.turn
        next_turn = "O" if state.turn == "X" else "X"
        return TicTacToeState(board=tuple(nxt), turn=next_turn)

    def terminal_utility(self, state: TicTacToeState) -> float:
        win = self.winner(state)
        if win == "X":
            return 1.0
        if win == "O":
            return -1.0
        if "." not in state.board:
            return 0.0
        raise ValueError("terminal_utility called on a non-terminal state.")

    def evaluate_heuristic(self, state: TicTacToeState) -> float:
        """Heuristic evaluation for depth-limited leaves, strictly in [-0.9, +0.9].

        Counts unblocked winning lines: 2-in-a-row weighted 3, 1-in-a-row weighted 1,
        normalized by 24 so heuristic leaves never collide with exact +/-1.0 terminal wins.
        """
        if self.is_terminal(state):
            return self.terminal_utility(state)
        score = 0
        b = state.board
        for line in WIN_LINES:
            cells = (b[line[0]], b[line[1]], b[line[2]])
            x_cnt = cells.count("X")
            o_cnt = cells.count("O")
            if o_cnt == 0 and x_cnt > 0:
                score += 3 if x_cnt == 2 else 1
            elif x_cnt == 0 and o_cnt > 0:
                score -= 3 if o_cnt == 2 else 1
        return max(-0.9, min(0.9, round(score / 24.0, 4)))

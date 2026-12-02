"""Transparent educational search environments: WeightedGridProblem & SlidingPuzzleProblem (AI-005)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

from .problem import ReversibleSearchProblem, Transition

GridPos = tuple[int, int]
PuzzleState = tuple[int, ...]

_GRID_MOVES: tuple[tuple[str, int, int], ...] = (
    ("UP", -1, 0),
    ("RIGHT", 0, 1),
    ("DOWN", 1, 0),
    ("LEFT", 0, -1),
)


class WeightedGridProblem(ReversibleSearchProblem[GridPos]):
    """2D 4-directional grid with obstacles and optional cell entry terrain weights."""

    def __init__(
        self,
        rows: int,
        cols: int,
        start: GridPos,
        goal: GridPos,
        obstacles: Iterable[GridPos] = (),
        terrain_costs: Mapping[GridPos, float] | None = None,
    ) -> None:
        if rows <= 0 or cols <= 0:
            raise ValueError("Grid rows and cols must be positive.")
        self.rows = rows
        self.cols = cols
        self.obstacles: frozenset[GridPos] = frozenset(obstacles)
        self._start = start
        self._goal = goal
        self.terrain_costs: dict[GridPos, float] = {
            k: float(v) for k, v in (terrain_costs or {}).items()
        }
        for pos, label in ((start, "start"), (goal, "goal")):
            if not self._in_bounds(pos) or pos in self.obstacles:
                raise ValueError(f"{label} {pos} is out of bounds or inside an obstacle.")
        for pos, cost in self.terrain_costs.items():
            if cost <= 0.0:
                raise ValueError(f"Terrain cost at {pos} must be > 0, got {cost}.")

    def _in_bounds(self, pos: GridPos) -> bool:
        return 0 <= pos[0] < self.rows and 0 <= pos[1] < self.cols

    @property
    def initial_state(self) -> GridPos:
        return self._start

    @property
    def goal_state(self) -> GridPos:
        return self._goal

    def is_goal(self, state: GridPos) -> bool:
        return state == self._goal

    def step_cost_to(self, target: GridPos) -> float:
        return self.terrain_costs.get(target, 1.0)

    def successors(self, state: GridPos) -> Sequence[Transition[GridPos]]:
        r, c = state
        out: list[Transition[GridPos]] = []
        for act, dr, dc in _GRID_MOVES:
            nxt = (r + dr, c + dc)
            if self._in_bounds(nxt) and nxt not in self.obstacles:
                out.append(Transition(act, nxt, self.step_cost_to(nxt)))
        return tuple(out)

    def predecessors(self, state: GridPos) -> Sequence[Transition[GridPos]]:
        r, c = state
        cost_into_state = self.step_cost_to(state)
        out: list[Transition[GridPos]] = []
        for act, dr, dc in _GRID_MOVES:
            prev = (r - dr, c - dc)
            if self._in_bounds(prev) and prev not in self.obstacles:
                out.append(Transition(act, prev, cost_into_state))
        return tuple(out)

    def manhattan_heuristic(self, state: GridPos) -> float:
        """Admissible when all terrain costs >= 1.0."""
        min_step = min(self.terrain_costs.values(), default=1.0)
        min_step = min(1.0, min_step)
        return min_step * float(abs(state[0] - self._goal[0]) + abs(state[1] - self._goal[1]))

    def all_valid_states(self) -> tuple[GridPos, ...]:
        return tuple(
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) not in self.obstacles
        )


class SlidingPuzzleProblem(ReversibleSearchProblem[PuzzleState]):
    """Classic 3x3 8-puzzle (0 represents the blank tile; goal is (1,2,3,4,5,6,7,8,0))."""

    GOAL: PuzzleState = (1, 2, 3, 4, 5, 6, 7, 8, 0)

    def __init__(self, start: Sequence[int], goal: Sequence[int] = GOAL) -> None:
        self._start = tuple(int(x) for x in start)
        self._goal = tuple(int(x) for x in goal)
        if sorted(self._start) != list(range(9)) or sorted(self._goal) != list(range(9)):
            raise ValueError("8-puzzle states must be permutations of 0..8.")
        self._goal_positions: dict[int, tuple[int, int]] = {
            tile: divmod(idx, 3) for idx, tile in enumerate(self._goal)
        }

    @staticmethod
    def is_solvable(start: Sequence[int], goal: Sequence[int] = GOAL) -> bool:
        """Return True iff start and goal have identical inversion parity."""
        def inversions(seq: Sequence[int]) -> int:
            tiles = [x for x in seq if x != 0]
            return sum(
                1
                for i in range(len(tiles))
                for j in range(i + 1, len(tiles))
                if tiles[i] > tiles[j]
            )
        return (inversions(start) % 2) == (inversions(goal) % 2)

    @property
    def initial_state(self) -> PuzzleState:
        return self._start

    @property
    def goal_state(self) -> PuzzleState:
        return self._goal

    def is_goal(self, state: PuzzleState) -> bool:
        return state == self._goal

    def successors(self, state: PuzzleState) -> Sequence[Transition[PuzzleState]]:
        blank = state.index(0)
        br, bc = divmod(blank, 3)
        out: list[Transition[PuzzleState]] = []
        for act, dr, dc in _GRID_MOVES:
            nr, nc = br + dr, bc + dc
            if 0 <= nr < 3 and 0 <= nc < 3:
                swap_idx = nr * 3 + nc
                nxt = list(state)
                nxt[blank], nxt[swap_idx] = nxt[swap_idx], nxt[blank]
                out.append(Transition(act, tuple(nxt), 1.0))
        return tuple(out)

    def predecessors(self, state: PuzzleState) -> Sequence[Transition[PuzzleState]]:
        # Every blank-tile move is symmetrically reversible with inverse direction.
        inverse = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
        return tuple(
            Transition(inverse[t.action], t.next_state, t.step_cost)
            for t in self.successors(state)
        )

    def misplaced_tiles_heuristic(self, state: PuzzleState) -> float:
        """Admissible heuristic h1: count of non-blank tiles not in goal position."""
        return float(sum(1 for i, tile in enumerate(state) if tile != 0 and tile != self._goal[i]))

    def manhattan_heuristic(self, state: PuzzleState) -> float:
        """Admissible & consistent heuristic h2: sum of Manhattan distances of tiles 1..8."""
        total = 0
        for idx, tile in enumerate(state):
            if tile == 0:
                continue
            r, c = divmod(idx, 3)
            gr, gc = self._goal_positions[tile]
            total += abs(r - gr) + abs(c - gc)
        return float(total)

"""Simple intelligent agents operating in a simulated 2D grid environment (AI-001).

Demonstrates the percept -> decision -> action -> environment-transition -> reward
cycle using two deterministic agents:
1. SimpleReflexCleaningAgent: acts only on the current cell percept.
2. ModelBasedCleaningAgent: maintains an internal map of visited/dirty cells and
   moves deliberately toward remaining dirt.

Time Complexity:
    SimpleReflexCleaningAgent.select_action: O(1) per step.
    ModelBasedCleaningAgent.select_action: O(W * H) per step to locate the nearest
    known dirty cell on a W x H grid.
Space Complexity:
    O(W * H) to store the grid environment and (for the model-based agent) visited state.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

Position = tuple[int, int]

VALID_ACTIONS = ("CLEAN", "UP", "DOWN", "LEFT", "RIGHT", "NOOP")
ACTION_DELTAS: dict[str, Position] = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
    "CLEAN": (0, 0),
    "NOOP": (0, 0),
}


@dataclass(frozen=True)
class Percept:
    """Observation received by an agent at a single time step."""

    position: Position
    is_dirty: bool
    grid_rows: int
    grid_cols: int
    known_dirty_cells: frozenset[Position]


@dataclass(frozen=True)
class StepRecord:
    """Trace entry for one environment step."""

    step: int
    position_before: Position
    action: str
    position_after: Position
    reward: float
    remaining_dirt: int


@dataclass(frozen=True)
class AgentSimulationResult:
    """Full outcome of simulating an agent in the grid environment."""

    agent_name: str
    steps_taken: int
    total_reward: float
    cleaned_all_dirt: bool
    remaining_dirt: int
    trace: tuple[StepRecord, ...]


class GridEnvironment:
    """Deterministic 2D grid environment with dirty cells and optional obstacles."""

    def __init__(
        self,
        rows: int,
        cols: int,
        start: Position,
        dirty_cells: Iterable[Position],
        obstacles: Iterable[Position] = (),
    ) -> None:
        if isinstance(rows, bool) or not isinstance(rows, int) or rows <= 0:
            raise ValueError("rows must be a positive integer.")
        if isinstance(cols, bool) or not isinstance(cols, int) or cols <= 0:
            raise ValueError("cols must be a positive integer.")
        self.rows = rows
        self.cols = cols
        self.obstacles: frozenset[Position] = frozenset(obstacles)
        self._validate_position(start, "start")
        if start in self.obstacles:
            raise ValueError("start position cannot be inside an obstacle.")

        dirty_set: set[Position] = set()
        for cell in dirty_cells:
            self._validate_position(cell, "dirty cell")
            if cell in self.obstacles:
                raise ValueError(f"Dirty cell {cell} cannot overlap with an obstacle.")
            dirty_set.add(cell)

        self.agent_position: Position = start
        self.dirty_cells: set[Position] = dirty_set

    def _validate_position(self, pos: Position, label: str) -> None:
        if not isinstance(pos, tuple) or len(pos) != 2:
            raise TypeError(f"{label} must be a (row, col) tuple.")
        r, c = pos
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            raise ValueError(
                f"{label} {pos} is out of bounds for {self.rows}x{self.cols} grid."
            )

    def get_percept(self) -> Percept:
        """Return the current percept for the agent."""
        return Percept(
            position=self.agent_position,
            is_dirty=self.agent_position in self.dirty_cells,
            grid_rows=self.rows,
            grid_cols=self.cols,
            known_dirty_cells=frozenset(self.dirty_cells),
        )

    def step(self, action: str) -> float:
        """Apply an action and return the scalar reward.

        Reward schedule:
            +10.0 for cleaning a dirty cell
            -1.0  for moving or attempting an unnecessary CLEAN
            -2.0  for bumping into a wall or obstacle
            0.0   for NOOP
        """
        if action not in VALID_ACTIONS:
            raise ValueError(f"Unknown action {action!r}. Expected one of {VALID_ACTIONS}.")

        if action == "CLEAN":
            if self.agent_position in self.dirty_cells:
                self.dirty_cells.remove(self.agent_position)
                return 10.0
            return -1.0

        if action == "NOOP":
            return 0.0

        dr, dc = ACTION_DELTAS[action]
        nr, nc = self.agent_position[0] + dr, self.agent_position[1] + dc
        if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in self.obstacles:
            self.agent_position = (nr, nc)
            return -1.0
        # Agent bumped into wall or obstacle; position remains unchanged.
        return -2.0


class SimpleReflexCleaningAgent:
    """Reflex agent that cleans if current cell is dirty, else sweeps row-by-row."""

    name = "SimpleReflexCleaningAgent"

    def select_action(self, percept: Percept) -> str:
        if percept.is_dirty:
            return "CLEAN"
        r, c = percept.position
        # Simple deterministic snake sweep without memory of dirt locations.
        if r % 2 == 0:
            if c + 1 < percept.grid_cols:
                return "RIGHT"
            if r + 1 < percept.grid_rows:
                return "DOWN"
        else:
            if c - 1 >= 0:
                return "LEFT"
            if r + 1 < percept.grid_rows:
                return "DOWN"
        return "NOOP"


class ModelBasedCleaningAgent:
    """Goal-directed agent that moves toward the nearest remaining dirty cell."""

    name = "ModelBasedCleaningAgent"

    def select_action(self, percept: Percept) -> str:
        if percept.is_dirty:
            return "CLEAN"
        if not percept.known_dirty_cells:
            return "NOOP"

        r, c = percept.position
        # Choose nearest dirty cell by Manhattan distance (tie-break by coordinate).
        target = min(
            percept.known_dirty_cells,
            key=lambda cell: (abs(cell[0] - r) + abs(cell[1] - c), cell),
        )
        tr, tc = target
        if tr < r:
            return "UP"
        if tr > r:
            return "DOWN"
        if tc < c:
            return "LEFT"
        if tc > c:
            return "RIGHT"
        return "NOOP"


def simulate_agent(
    env: GridEnvironment,
    agent: SimpleReflexCleaningAgent | ModelBasedCleaningAgent,
    *,
    max_steps: int = 30,
) -> AgentSimulationResult:
    """Run an agent in an environment until all dirt is cleaned or max_steps elapses."""
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
        raise ValueError("max_steps must be a positive integer.")

    total_reward = 0.0
    trace: list[StepRecord] = []

    for step_idx in range(1, max_steps + 1):
        percept = env.get_percept()
        pos_before = env.agent_position
        action = agent.select_action(percept)
        reward = env.step(action)
        total_reward += reward
        trace.append(
            StepRecord(
                step=step_idx,
                position_before=pos_before,
                action=action,
                position_after=env.agent_position,
                reward=reward,
                remaining_dirt=len(env.dirty_cells),
            )
        )
        if not env.dirty_cells and action == "NOOP":
            break
        if not env.dirty_cells:
            break

    return AgentSimulationResult(
        agent_name=agent.name,
        steps_taken=len(trace),
        total_reward=total_reward,
        cleaned_all_dirt=len(env.dirty_cells) == 0,
        remaining_dirt=len(env.dirty_cells),
        trace=tuple(trace),
    )


if __name__ == "__main__":
    dirty = [(0, 2), (2, 1)]
    env_reflex = GridEnvironment(rows=3, cols=3, start=(0, 0), dirty_cells=dirty)
    env_model = GridEnvironment(rows=3, cols=3, start=(0, 0), dirty_cells=dirty)

    res_reflex = simulate_agent(env_reflex, SimpleReflexCleaningAgent(), max_steps=20)
    res_model = simulate_agent(env_model, ModelBasedCleaningAgent(), max_steps=20)

    print("Intelligent Agent Simulation Demo (3x3 Grid)")
    for res in (res_reflex, res_model):
        print(
            f"  {res.agent_name}: steps={res.steps_taken}, "
            f"total_reward={res.total_reward:.1f}, cleaned_all={res.cleaned_all_dirt}"
        )

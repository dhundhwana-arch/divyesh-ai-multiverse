#!/usr/bin/env python3
"""Example 3: University Exam Timetabling CSP (student conflicts, instructor availability & room limits)."""

from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parent.parent
if str(TOPIC_ROOT) not in sys.path:
    sys.path.insert(0, str(TOPIC_ROOT))

from code.backtracking import solve_backtracking
from code.csp_model import CSP, Constraint, binary_constraint, unary_constraint


def build_exam_timetabling_csp() -> CSP:
    """Assign (time_slot, room) pairs to 6 exams with student conflicts, unary bans, and room uniqueness.

    Simplification note: Assumes single-session fixed-duration exams and 2 rooms per slot.
    """
    exams = ("AI_101", "Algorithms", "Databases", "Networks", "OS_Lab", "Compiler_Design")
    slots_rooms = tuple(
        (slot, room)
        for slot in ("Mon_AM", "Mon_PM", "Tue_AM", "Tue_PM")
        for room in ("Hall_A", "Hall_B")
    )
    domains = {e: slots_rooms for e in exams}

    constraints: list[Constraint] = []

    # 1. Unary constraint: OS_Lab instructor unavailable on Mon_AM; AI_101 requires Hall_A
    constraints.append(unary_constraint("OS_Lab", lambda sr: sr[0] != "Mon_AM", "OS_Lab_not_Mon_AM"))
    constraints.append(unary_constraint("AI_101", lambda sr: sr[1] == "Hall_A", "AI_101_in_Hall_A"))

    # 2. Binary student-conflict constraints: conflicting exams cannot share the same time slot
    student_conflicts = (
        ("AI_101", "Algorithms"),
        ("AI_101", "Databases"),
        ("Algorithms", "OS_Lab"),
        ("Databases", "Networks"),
        ("Networks", "Compiler_Design"),
        ("OS_Lab", "Compiler_Design"),
    )
    for a, b in student_conflicts:
        constraints.append(binary_constraint(a, b, lambda x, y: x[0] != y[0], f"no_time_overlap({a},{b})"))

    # 3. Resource uniqueness: no two exams can occupy the exact same (slot, room)
    for i in range(len(exams)):
        for j in range(i + 1, len(exams)):
            a, b = exams[i], exams[j]
            constraints.append(binary_constraint(a, b, lambda x, y: x != y, f"unique_room({a},{b})"))

    return CSP(exams, domains, constraints)


if __name__ == "__main__":
    csp = build_exam_timetabling_csp()
    sol = solve_backtracking(csp, variable_ordering="mrv_degree", value_ordering="lcv", inference="forward_checking")
    print("Example 3: University Exam Timetabling CSP")
    print(
        f"  Solved: {sol.solved} | Valid: {csp.validate_solution(sol.assignment)} | "
        f"Nodes: {sol.stats.nodes_visited} | Backtracks: {sol.stats.backtracks}"
    )
    for exam, (slot, room) in sorted(sol.assignment.items()):
        print(f"    {exam:<16s} -> {slot:<8s} ({room})")

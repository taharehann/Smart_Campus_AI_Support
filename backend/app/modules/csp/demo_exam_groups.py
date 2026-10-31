"""
Canonical G1–G6 presentation scheduling benchmark scenario from the project specification figure.
Models 6 presentation groups, examiner clashes, supervisor clashes, and precedence constraints (design.md §6.5, CSP-008).
"""

from typing import Dict, Any, Tuple
from app.modules.csp.variables import CSPVariable, CSPProblem
from app.modules.csp.constraints import BinaryNotEqualConstraint, PrecedenceConstraint
from app.modules.csp.solver import CSPSolver


def build_canonical_g1_g6_problem() -> CSPProblem:
    """
    Purpose : Build the official canonical benchmark CSP problem from project specification §3.5 figure.
    Inputs  : None.
    Returns : CSPProblem: Problem formulation with G1..G6, 4 slots, binary inequality and precedence constraints.
    Raises  : None.
    """
    problem = CSPProblem()
    slots = ["Slot1", "Slot2", "Slot3", "Slot4"]

    # 1. Variables G1 to G6
    for g_id in ["G1", "G2", "G3", "G4", "G5", "G6"]:
        problem.add_variable(CSPVariable(name=g_id, domain=list(slots)))

    # 2. Constraints from project diagram:
    # Clique 1: G1, G2, G4 all pairwise distinct
    problem.add_constraint(BinaryNotEqualConstraint("G1", "G2", name="G1≠G2"))
    problem.add_constraint(BinaryNotEqualConstraint("G1", "G4", name="G1≠G4"))
    problem.add_constraint(BinaryNotEqualConstraint("G2", "G4", name="G2≠G4"))

    # Clique 2: G3, G5, G6 all pairwise distinct
    problem.add_constraint(BinaryNotEqualConstraint("G3", "G5", name="G3≠G5"))
    problem.add_constraint(BinaryNotEqualConstraint("G3", "G6", name="G3≠G6"))
    problem.add_constraint(BinaryNotEqualConstraint("G5", "G6", name="G5≠G6"))

    # Examiner Clash: G1 ≠ G3
    problem.add_constraint(
        BinaryNotEqualConstraint("G1", "G3", name="ExaminerClash", description="Examiner shared between G1 and G3")
    )

    # Supervisor Clash: G2 ≠ G5
    problem.add_constraint(
        BinaryNotEqualConstraint("G2", "G5", name="SupervisorClash", description="Supervisor shared between G2 and G5")
    )

    # Precedence: G4 < G3 (G4 presentation must precede G3)
    problem.add_constraint(
        PrecedenceConstraint("G4", "G3", name="Precedence(G4<G3)", description="G4 must present before G3")
    )

    return problem


def solve_canonical_g1_g6() -> Tuple[Dict[str, str], int, int]:
    """
    Purpose : Solve the canonical G1–G6 benchmark problem using the backtracking solver.
    Inputs  : None.
    Returns : tuple: (assignment: dict, constraints_checked: int, backtracks: int).
    Raises  : RuntimeError if benchmark has no solution.
    """
    problem = build_canonical_g1_g6_problem()
    solver = CSPSolver()
    solution, checks, backtracks, _ = solver.solve(problem)

    if solution is None:
        raise RuntimeError("Benchmark G1-G6 scenario failed to find a valid schedule")

    return solution, checks, backtracks


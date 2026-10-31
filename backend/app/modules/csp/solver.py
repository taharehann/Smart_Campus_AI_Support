"""
Backtracking CSP solver with MRV, LCV, and Forward Checking.
Solves discrete finite-domain constraint satisfaction problems with conflict logging (design.md §6.5, CSP-004..CSP-007).
"""

from typing import Dict, Any, List, Tuple, Optional, Set
from app.modules.csp.variables import CSPProblem
from app.modules.csp.constraints import Constraint


def is_consistent(
    var: str,
    val: Any,
    assignment: Dict[str, Any],
    constraints: List[Constraint],
) -> Tuple[bool, Optional[Constraint]]:
    """
    Purpose : Check if assigning val to var violates any constraint with currently assigned variables.
    Inputs  : var (str): Target variable; val (Any): Candidate value;
              assignment (dict): Current partial assignment; constraints (list): Problem constraints.
    Returns : tuple: (is_valid: bool, violated_constraint: Constraint | None).
    Raises  : None.
    """
    temp_assignment = dict(assignment)
    temp_assignment[var] = val

    for constraint in constraints:
        if var in constraint.scope:
            if not constraint.is_satisfied(temp_assignment):
                return False, constraint

    return True, None


def select_unassigned_variable(
    problem: CSPProblem,
    assignment: Dict[str, Any],
    domains: Dict[str, List[Any]],
) -> str:
    """
    Purpose : Select next variable using Minimum Remaining Values (MRV) with Degree heuristic tie-break.
    Inputs  : problem (CSPProblem): Problem formulation; assignment (dict): Current assignment; domains (dict): Active domains.
    Returns : str: Selected unassigned variable name.
    Raises  : None.
    """
    unassigned = [v for v in problem.variables.keys() if v not in assignment]

    def _degree(var_name: str) -> int:
        count = 0
        for c in problem.constraints:
            if var_name in c.scope:
                other_unassigned = any(v in unassigned and v != var_name for v in c.scope)
                if other_unassigned:
                    count += 1
        return count

    # Sort primarily by domain size ascending (MRV), secondarily by degree descending
    unassigned.sort(key=lambda v: (len(domains[v]), -_degree(v)))
    return unassigned[0]


def order_domain_values(
    var: str,
    domains: Dict[str, List[Any]],
    constraints: List[Constraint],
    assignment: Dict[str, Any],
) -> List[Any]:
    """
    Purpose : Order domain values using the Least Constraining Value (LCV) heuristic.
    Inputs  : var (str): Variable to assign; domains (dict): Current domains;
              constraints (list): Constraints; assignment (dict): Current assignment.
    Returns : list: Domain values ordered from least constraining to most constraining.
    Raises  : None.
    """
    domain = domains[var]
    if len(domain) <= 1:
        return list(domain)

    # Count how many choices each value eliminates for neighbor variables
    def _elimination_count(val: Any) -> int:
        eliminated = 0
        temp_assignment = dict(assignment)
        temp_assignment[var] = val

        for c in constraints:
            if var in c.scope:
                for other_var in c.scope:
                    if other_var != var and other_var not in assignment:
                        for other_val in domains[other_var]:
                            check_assign = dict(temp_assignment)
                            check_assign[other_var] = other_val
                            if not c.is_satisfied(check_assign):
                                eliminated += 1
        return eliminated

    return sorted(domain, key=_elimination_count)


def forward_check(
    var: str,
    val: Any,
    domains: Dict[str, List[Any]],
    constraints: List[Constraint],
    assignment: Dict[str, Any],
) -> Optional[Dict[str, List[Any]]]:
    """
    Purpose : Forward check to prune impossible values from neighboring unassigned variables.
    Inputs  : var (str): Assigned variable; val (Any): Assigned value; domains (dict): Active domains;
              constraints (list): Constraints; assignment (dict): Current partial assignment.
    Returns : dict: Updated pruned domains mapping, or None if domain wipeout occurs.
    Raises  : None.
    """
    new_domains = {v: list(d) for v, d in domains.items()}
    new_domains[var] = [val]

    temp_assignment = dict(assignment)
    temp_assignment[var] = val

    for c in constraints:
        if var in c.scope:
            for other_var in c.scope:
                if other_var != var and other_var not in assignment:
                    pruned_list = []
                    for other_val in new_domains[other_var]:
                        check_assign = dict(temp_assignment)
                        check_assign[other_var] = other_val
                        if c.is_satisfied(check_assign):
                            pruned_list.append(other_val)

                    # Domain wipeout detected (Forward checking failure)
                    if not pruned_list:
                        return None
                    new_domains[other_var] = pruned_list

    return new_domains


class CSPSolver:
    """Recursive backtracking solver with Forward Checking and MRV/LCV heuristics."""

    def __init__(self, max_steps: int = 10000) -> None:
        """
        Purpose : Initialize solver with step cap to prevent infinite loops.
        Inputs  : max_steps (int): Maximum allowable search transitions.
        Returns : None.
        Raises  : None.
        """
        self.max_steps = max_steps
        self.constraints_checked = 0
        self.backtracks = 0
        self.conflicts: List[str] = []

    def solve(
        self, problem: CSPProblem
    ) -> Tuple[Optional[Dict[str, Any]], int, int, List[str]]:
        """
        Purpose : Find a conflict-free variable assignment satisfying all constraints.
        Inputs  : problem (CSPProblem): Formulated CSP problem.
        Returns : tuple: (solution: dict | None, constraints_checked: int, backtracks: int, conflicts: list of str).
        Raises  : None.
        """
        self.constraints_checked = 0
        self.backtracks = 0
        self.conflicts = []

        initial_domains = {
            v_name: list(var.domain) for v_name, var in problem.variables.items()
        }

        # Check for initial empty domains
        for v_name, dom in initial_domains.items():
            if not dom:
                self.conflicts.append(f"Initial domain for '{v_name}' is empty.")
                return None, self.constraints_checked, self.backtracks, self.conflicts

        solution = self._backtrack({}, initial_domains, problem, steps=0)
        return solution, self.constraints_checked, self.backtracks, self.conflicts

    def _backtrack(
        self,
        assignment: Dict[str, Any],
        domains: Dict[str, List[Any]],
        problem: CSPProblem,
        steps: int,
    ) -> Optional[Dict[str, Any]]:
        """Recursive backtracking procedure."""
        if len(assignment) == len(problem.variables):
            return assignment

        if steps >= self.max_steps:
            self.conflicts.append("Maximum solver transition steps reached (Timeout).")
            return None

        var = select_unassigned_variable(problem, assignment, domains)
        ordered_values = order_domain_values(var, domains, problem.constraints, assignment)

        for val in ordered_values:
            self.constraints_checked += 1
            consistent, violated_c = is_consistent(var, val, assignment, problem.constraints)

            if not consistent:
                self.conflicts.append(
                    f"Assigning {val} to {var} violated constraint '{violated_c.name}'"
                )
                continue

            # Forward check
            pruned_domains = forward_check(var, val, domains, problem.constraints, assignment)
            if pruned_domains is None:
                self.backtracks += 1
                continue

            assignment[var] = val
            result = self._backtrack(assignment, pruned_domains, problem, steps + 1)
            if result is not None:
                return result

            # Backtrack
            del assignment[var]
            self.backtracks += 1

        return None


"""
First-Order Logic unification algorithm for Horn clauses.
Implements syntactic unification over variables and ground constants (design.md §6.4, LOGIC-003).
"""

from typing import Optional, Dict
from app.modules.logic_kb.terms import Term, Var, Const, Atom, Substitution


def substitute_term(term: Term, subst: Substitution) -> Term:
    """
    Purpose : Recursively apply substitution dictionary to a term.
    Inputs  : term (Term): Variable or Constant; subst (Substitution): Mapping of Var to Term.
    Returns : Term: Resolved term after substitution.
    Raises  : None.
    """
    if isinstance(term, Var) and term in subst:
        return substitute_term(subst[term], subst)
    return term


def substitute(atom: Atom, subst: Substitution) -> Atom:
    """
    Purpose : Apply a variable substitution mapping to an Atom.
    Inputs  : atom (Atom): Target atom; subst (Substitution): Var -> Term mapping.
    Returns : Atom: New atom with substituted arguments.
    Raises  : None.
    """
    new_args = tuple(substitute_term(arg, subst) for arg in atom.args)
    return Atom(predicate=atom.predicate, args=new_args)


def unify_var(var: Var, term: Term, subst: Substitution) -> Optional[Substitution]:
    """
    Purpose : Unify a variable with a term in the context of an existing substitution.
    Inputs  : var (Var): Variable to bind; term (Term): Candidate term; subst (Substitution): Current mapping.
    Returns : Updated Substitution mapping, or None if occurs check or clash fails.
    Raises  : None.
    """
    if var in subst:
        return unify_terms(subst[var], term, subst)
    if isinstance(term, Var) and term in subst:
        return unify_terms(var, subst[term], subst)
    # Variable binds to term
    new_subst = dict(subst)
    new_subst[var] = term
    return new_subst


def unify_terms(t1: Term, t2: Term, subst: Optional[Substitution]) -> Optional[Substitution]:
    """
    Purpose : Unify two terms (variable-variable, variable-constant, or constant-constant).
    Inputs  : t1 (Term), t2 (Term): Terms to unify; subst (Substitution | None): Current mapping.
    Returns : Updated Substitution dictionary, or None if terms cannot unify.
    Raises  : None.
    """
    if subst is None:
        return None
    t1 = substitute_term(t1, subst)
    t2 = substitute_term(t2, subst)

    if t1 == t2:
        return subst
    if isinstance(t1, Var):
        return unify_var(t1, t2, subst)
    if isinstance(t2, Var):
        return unify_var(t2, t1, subst)
    return None


def unify(a1: Atom, a2: Atom, subst: Optional[Substitution] = None) -> Optional[Substitution]:
    """
    Purpose : Most General Unifier (MGU) of two first-order atoms.
    Inputs  : a1 (Atom), a2 (Atom): Atoms to unify; subst (Substitution, optional): Initial substitution.
    Returns : Substitution dictionary if a1 and a2 unify; None if unifiable.
    Raises  : None.
    """
    if subst is None:
        subst = {}

    if a1.predicate != a2.predicate or len(a1.args) != len(a2.args):
        return None

    current_subst: Optional[Substitution] = dict(subst)
    for arg1, arg2 in zip(a1.args, a2.args):
        current_subst = unify_terms(arg1, arg2, current_subst)
        if current_subst is None:
            return None

    return current_subst


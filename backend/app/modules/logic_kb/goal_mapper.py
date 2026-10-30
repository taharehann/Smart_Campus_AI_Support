"""
Goal mapping service translating high-level CampusRequests into ground First-Order Logic query atoms.
Eliminates free-form NLP and provides fixed, deterministic goal translation (design.md §6.4, LOGIC-011).
"""

from app.schemas.request import CampusRequest
from app.modules.logic_kb.terms import Atom, Const


def map_request_to_goal(request: CampusRequest, kb_subject: str) -> Atom:
    """
    Purpose : Deterministically translate a structured CampusRequest into a ground First-Order Logic goal atom.
    Inputs  : request (CampusRequest): Validated campus request object; kb_subject (str): Ground constant for requester (e.g. 'Ali').
    Returns : Atom: Ground goal atom to prove via knowledge base entailment (e.g., Eligible(Ali, AI), MayBook(Ali, Lab1)).
    Raises  : None.
    """
    subj = Const(kb_subject)

    # 1. Direct query action mapping
    if request.query:
        action = request.query.action.lower()
        target = request.query.subject.strip()

        if action in {"enroll", "enroll_course", "eligibility", "course_eligibility"}:
            return Atom(predicate="Eligible", args=(subj, Const(target)))

        if action in {"use_lab", "lab_access", "lab"}:
            return Atom(predicate="UsedLab", args=(subj, Const(target)))

        if action in {"book", "booking", "may_book", "reserve"}:
            return Atom(predicate="MayBook", args=(subj, Const(target)))

    # 2. Booking request mapping
    if request.booking:
        # Default to Lab1 if specific room is not specified
        room = request.booking.resource_id or "Lab1"
        return Atom(predicate="MayBook", args=(subj, Const(room)))

    # 3. Default fallback goal for student/instructor validation
    return Atom(predicate="Eligible", args=(subj, Const("AI")))


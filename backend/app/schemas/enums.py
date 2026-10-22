"""
Enumerations for CampusAI domain and request contracts.
Directly implements design.md §7.1.
"""

from enum import Enum


class Role(str, Enum):
    """
    User roles supported by the system.
    """
    STUDENT = "student"
    INSTRUCTOR = "instructor"
    STAFF = "staff"


class RequestType(str, Enum):
    """
    Five canonical request types.
    """
    NAVIGATION_ONLY = "Navigation_Only"
    ELIGIBILITY_CHECK = "Eligibility_Check"
    BOOKING_OR_SCHEDULING = "Booking_or_Scheduling"
    URGENT_SERVICE_REQUEST = "Urgent_Service_Request"
    FULL_SERVICE_REQUEST = "Full_Service_Request"


class Priority(str, Enum):
    """
    Multiclass urgency/priority predictions from ANN.
    """
    LOW = "Low"
    NORMAL = "Normal"
    HIGH = "High"
    URGENT = "Urgent"


class GraphMode(str, Enum):
    """
    Graph traversal mode for route computation.
    """
    UNWEIGHTED = "unweighted"
    WEIGHTED = "weighted"


class Status(str, Enum):
    """
    Overall request processing lifecycle status.
    """
    COMPLETED = "completed"
    REJECTED = "rejected"
    TRIAGED = "triaged"
    UNSCHEDULABLE = "unschedulable"
    PARTIAL = "partial"
    FAILED = "failed"


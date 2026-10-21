"""
Central constants and configuration tokens for CampusAI.
Includes canonical request types, priority mappings, slot definitions, and campus locations.
"""

from typing import List, Dict

# Canonical Request Types
REQUEST_TYPE_NAVIGATION: str = "Navigation_Only"
REQUEST_TYPE_ELIGIBILITY: str = "Eligibility_Check"
REQUEST_TYPE_BOOKING: str = "Booking_or_Scheduling"
REQUEST_TYPE_URGENT: str = "Urgent_Service_Request"
REQUEST_TYPE_FULL_SERVICE: str = "Full_Service_Request"

ALL_REQUEST_TYPES: List[str] = [
    REQUEST_TYPE_NAVIGATION,
    REQUEST_TYPE_ELIGIBILITY,
    REQUEST_TYPE_BOOKING,
    REQUEST_TYPE_URGENT,
    REQUEST_TYPE_FULL_SERVICE,
]

# Supported User Roles
ROLE_STUDENT: str = "student"
ROLE_INSTRUCTOR: str = "instructor"
ROLE_STAFF: str = "staff"

ALL_ROLES: List[str] = [
    ROLE_STUDENT,
    ROLE_INSTRUCTOR,
    ROLE_STAFF,
]

# Priority Levels
PRIORITY_LOW: str = "Low"
PRIORITY_NORMAL: str = "Normal"
PRIORITY_HIGH: str = "High"
PRIORITY_URGENT: str = "Urgent"

ALL_PRIORITIES: List[str] = [
    PRIORITY_LOW,
    PRIORITY_NORMAL,
    PRIORITY_HIGH,
    PRIORITY_URGENT,
]

# Graph Modes
GRAPH_MODE_UNWEIGHTED: str = "unweighted"
GRAPH_MODE_WEIGHTED: str = "weighted"

ALL_GRAPH_MODES: List[str] = [
    GRAPH_MODE_UNWEIGHTED,
    GRAPH_MODE_WEIGHTED,
]

# Pipeline Processing Statuses
STATUS_COMPLETED: str = "completed"
STATUS_REJECTED: str = "rejected"
STATUS_TRIAGED: str = "triaged"
STATUS_UNSCHEDULABLE: str = "unschedulable"
STATUS_PARTIAL: str = "partial"
STATUS_FAILED: str = "failed"

ALL_STATUSES: List[str] = [
    STATUS_COMPLETED,
    STATUS_REJECTED,
    STATUS_TRIAGED,
    STATUS_UNSCHEDULABLE,
    STATUS_PARTIAL,
    STATUS_FAILED,
]

# 13 Canonical Campus Locations
CAMPUS_LOCATIONS: List[str] = [
    "Main_Gate",
    "Bus_Stop",
    "Parking",
    "Medical_Center",
    "Hostel",
    "Admin_Block",
    "Cafeteria",
    "Student_Services",
    "Library",
    "Science_Block",
    "Exam_Hall",
    "AI_Lab",
    "Seminar_Room",
]

# Discrete Slot Grid (Mon - Fri, slots 09:00 to 17:00)
SLOT_GRID: List[str] = [
    f"{day}-{hour:02d}"
    for day in ["Mon", "Tue", "Wed", "Thu", "Fri"]
    for hour in [9, 10, 11, 12, 14, 15, 16]
]


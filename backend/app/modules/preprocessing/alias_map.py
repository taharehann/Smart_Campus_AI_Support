"""
Alias mappings and string token normalization for CampusAI.
Maps colloquial user-entered names to canonical identifiers for locations, resources, and actions.
"""

from typing import Dict, Optional


def normalize_token(text: str) -> str:
    """
    Purpose : Convert string token to lowercase alphanumeric key for dictionary lookup.
    Inputs  : text (str): Raw string with potential punctuation/whitespace.
    Returns : str: Lowercase stripped alphanumeric token with underscores collapsed.
    Raises  : None.
    """
    if not text:
        return ""
    cleaned = "".join(c.lower() if c.isalnum() else "_" for c in text.strip())
    # Collapse multiple consecutive underscores
    parts = [p for p in cleaned.split("_") if p]
    return "_".join(parts)


LOCATION_ALIASES: Dict[str, str] = {
    # Main Gate
    "main_gate": "Main_Gate",
    "maingate": "Main_Gate",
    "main_entrance": "Main_Gate",
    "gate": "Main_Gate",
    # Bus Stop
    "bus_stop": "Bus_Stop",
    "busstop": "Bus_Stop",
    "bus": "Bus_Stop",
    "campus_bus_stop": "Bus_Stop",
    # Parking
    "parking": "Parking",
    "car_parking": "Parking",
    "car_park": "Parking",
    "parking_lot": "Parking",
    # Medical Center
    "medical_center": "Medical_Center",
    "medicalcenter": "Medical_Center",
    "clinic": "Medical_Center",
    "medical": "Medical_Center",
    "infirmary": "Medical_Center",
    # Hostel
    "hostel": "Hostel",
    "dorm": "Hostel",
    "dorms": "Hostel",
    "dormitory": "Hostel",
    "student_hostel": "Hostel",
    # Admin Block
    "admin_block": "Admin_Block",
    "adminblock": "Admin_Block",
    "admin": "Admin_Block",
    "administration": "Admin_Block",
    # Cafeteria
    "cafeteria": "Cafeteria",
    "cafe": "Cafeteria",
    "canteen": "Cafeteria",
    "campus_cafeteria": "Cafeteria",
    # Student Services
    "student_services": "Student_Services",
    "studentservices": "Student_Services",
    "services": "Student_Services",
    "ssc": "Student_Services",
    # Library
    "library": "Library",
    "lib": "Library",
    "central_library": "Library",
    "central_lib": "Library",
    "main_library": "Library",
    # Science Block
    "science_block": "Science_Block",
    "scienceblock": "Science_Block",
    "science": "Science_Block",
    # Exam Hall
    "exam_hall": "Exam_Hall",
    "examhall": "Exam_Hall",
    "examination_hall": "Exam_Hall",
    # AI Lab
    "ai_lab": "AI_Lab",
    "ailab": "AI_Lab",
    "artificial_intelligence_lab": "AI_Lab",
    "ai_robotics_lab": "AI_Lab",
    "ai_and_robotics_lab": "AI_Lab",
    # Seminar Room
    "seminar_room": "Seminar_Room",
    "seminarroom": "Seminar_Room",
    "seminar_hall": "Seminar_Room",
    "seminar": "Seminar_Room",
}

RESOURCE_ALIASES: Dict[str, str] = {
    "lab1": "Lab1",
    "lab_1": "Lab1",
    "computing_lab_1": "Lab1",
    "lab2": "Lab2",
    "lab_2": "Lab2",
    "computing_lab_2": "Lab2",
    "seminarhall1": "SeminarHall1",
    "seminar_hall_1": "SeminarHall1",
    "seminar_hall": "SeminarHall1",
    "examroom1": "ExamRoom1",
    "exam_room_1": "ExamRoom1",
    "exam_hall": "ExamRoom1",
    "room101": "Room101",
    "room_101": "Room101",
}

ACTION_ALIASES: Dict[str, str] = {
    "enroll": "enroll_course",
    "enrollment": "enroll_course",
    "enroll_course": "enroll_course",
    "register": "enroll_course",
    "use_lab": "use_lab",
    "uselab": "use_lab",
    "lab_access": "use_lab",
    "access_lab": "use_lab",
    "book": "book_resource",
    "booking": "book_resource",
    "reserve": "book_resource",
    "book_resource": "book_resource",
}


def resolve_location_alias(raw_location: Optional[str]) -> Optional[str]:
    """
    Purpose : Resolve user-entered location string against canonical campus node IDs.
    Inputs  : raw_location (str, optional): User-entered location name.
    Returns : str: Canonical location string if matched, else original stripped string.
    Raises  : None.
    """
    if not raw_location:
        return None
    token = normalize_token(raw_location)
    return LOCATION_ALIASES.get(token, raw_location.strip())


def resolve_resource_alias(raw_resource: Optional[str]) -> Optional[str]:
    """
    Purpose : Resolve user-entered resource identifier to canonical resource ID.
    Inputs  : raw_resource (str, optional): User-entered resource name.
    Returns : str: Canonical resource ID if matched, else original stripped string.
    Raises  : None.
    """
    if not raw_resource:
        return None
    token = normalize_token(raw_resource)
    return RESOURCE_ALIASES.get(token, raw_resource.strip())


def resolve_action_alias(raw_action: Optional[str]) -> Optional[str]:
    """
    Purpose : Resolve user-entered action string to canonical query action.
    Inputs  : raw_action (str, optional): Raw action verb.
    Returns : str: Canonical action identifier if matched, else original string.
    Raises  : None.
    """
    if not raw_action:
        return None
    token = normalize_token(raw_action)
    return ACTION_ALIASES.get(token, raw_action.strip())


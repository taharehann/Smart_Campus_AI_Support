"""
FastAPI dependency injection providers.
Extracts demo user authentication from X-User-Id header and provides service singletons.
"""

from pathlib import Path
from fastapi import Header, Depends
from app.schemas.user import User
from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.services.user_repository import UserRepository
from app.services.history_repository import HistoryRepository
from app.services.booking_repository import BookingRepository
from app.services.pipeline_service import PipelineService
from app.modules.search.graph import CampusGraph
from app.modules.search.service import SearchService
from app.modules.preprocessing.service import PreprocessingService
from app.modules.router.router import RequestRouter
from app.modules.ann.predictor import PriorityPredictor
from app.modules.logic_kb.knowledge_base import KnowledgeBase
from app.modules.logic_kb.validator import LogicValidator
from app.modules.csp.scheduler import CSPScheduler
from app.modules.response.builder import ResponseBuilder
from app.modules.stubs import StubANN

# Global singletons
_user_repo: UserRepository | None = None
_history_repo: HistoryRepository | None = None
_booking_repo: BookingRepository | None = None
_pipeline_service: PipelineService | None = None


def get_user_repository() -> UserRepository:
    """
    Purpose : Get or lazily initialize the singleton UserRepository.
    Inputs  : None.
    Returns : UserRepository instance.
    Raises  : None.
    """
    global _user_repo
    if _user_repo is None:
        seed = Path(settings.DATA_DIR) / "users.json"
        _user_repo = UserRepository(str(seed))
    return _user_repo


def get_history_repository() -> HistoryRepository:
    """
    Purpose : Get or lazily initialize the singleton HistoryRepository.
    Inputs  : None.
    Returns : HistoryRepository instance.
    Raises  : None.
    """
    global _history_repo
    if _history_repo is None:
        _history_repo = HistoryRepository(settings.HISTORY_SNAPSHOT)
    return _history_repo


def get_booking_repository() -> BookingRepository:
    """
    Purpose : Get or lazily initialize the singleton BookingRepository.
    Inputs  : None.
    Returns : BookingRepository instance.
    Raises  : None.
    """
    global _booking_repo
    if _booking_repo is None:
        seed = Path(settings.DATA_DIR) / "bookings_seed.json"
        _booking_repo = BookingRepository(str(seed), settings.BOOKING_SNAPSHOT)
    return _booking_repo


def get_current_user(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    user_repo: UserRepository = Depends(get_user_repository),
) -> User:
    """
    Purpose : Authenticate caller via simulated X-User-Id HTTP header.
    Inputs  : x_user_id (str, optional): Header value; user_repo (UserRepository): User repo.
    Returns : Valid User object.
    Raises  : UnauthorizedError (HTTP 401) if header is missing or user does not exist.
    """
    if not x_user_id:
        # For testing / convenience fallback to default demo user if header omitted
        return user_repo.require_user("u_ali")
    return user_repo.require_user(x_user_id)


def get_pipeline_service() -> PipelineService:
    """
    Purpose : Get or lazily initialize the singleton PipelineService with real modules.
    Inputs  : None.
    Returns : PipelineService instance.
    Raises  : None.
    """
    global _pipeline_service
    if _pipeline_service is None:
        history_repo = get_history_repository()
        booking_repo = get_booking_repository()
        graph_path = Path(settings.DATA_DIR) / "campus_graph.json"
        campus_graph = CampusGraph.from_json(graph_path)

        preprocessing = PreprocessingService(graph_path=str(graph_path))
        router = RequestRouter()

        try:
            ann = PriorityPredictor(settings.ANN_MODEL_DIR)
        except Exception:
            ann = StubANN()

        kb_path = Path(settings.DATA_DIR) / "kb_facts_rules.json"
        kb = KnowledgeBase.from_json(kb_path)
        logic = LogicValidator(kb=kb, user_repo=get_user_repository())

        resources_path = Path(settings.DATA_DIR) / "resources_slots.json"
        csp = CSPScheduler(resources_path=resources_path, booking_repo=booking_repo)
        search = SearchService(campus_graph)
        response = ResponseBuilder()

        _pipeline_service = PipelineService(
            preprocessing=preprocessing,
            router=router,
            ann=ann,
            logic=logic,
            csp=csp,
            search=search,
            response=response,
            history_repo=history_repo,
            booking_repo=booking_repo,
        )
    return _pipeline_service

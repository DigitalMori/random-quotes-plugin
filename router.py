from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.plugins.random_quotes.config import refresh_seconds
from app.services.store_settings import IStoreSettingsProvider, get_store_settings_provider
from app.plugins.random_quotes.service import INITIAL_QUOTES, QuoteService, quote_service_for  # noqa: F401
from app.core.permissions import require_permission
from app.schemas.user import UserInternal

router = APIRouter(prefix="/random-quotes", tags=["Plugin: Random Quotes"])


class QuoteResponse(BaseModel):
    id: int
    quote: str
    author: str
    category: str


class QuoteCreate(BaseModel):
    quote: str
    author: str
    category: str = "zen"


def get_quote_service(db: Session = Depends(get_db)) -> QuoteService:
    return quote_service_for(db)


def seed_initial_quotes_if_empty(db: Session) -> None:
    """Seed sample quotes if the table is empty (called by the plugin at startup)."""
    quote_service_for(db).seed_if_empty()


def _response(q) -> QuoteResponse:
    return QuoteResponse(id=q.id, quote=q.quote, author=q.author, category=q.category)


@router.get("/config", summary="Widget settings")
def get_widget_config(
    store: IStoreSettingsProvider = Depends(get_store_settings_provider),
    current_user: UserInternal = Depends(require_permission("quotes:read")),
):
    """Seconds between two quotes in the dashboard widget (0: no rotation)."""
    extra = getattr(store.get_or_create_settings(), "extra_settings", None) or {}
    return {"auto_refresh_seconds": refresh_seconds(extra)}


@router.get("/quote", response_model=QuoteResponse, summary="Get a random quote")
def get_random_quote(
    service: QuoteService = Depends(get_quote_service),
    current_user: UserInternal = Depends(require_permission("quotes:read")),
):
    """Return a single random quote from database."""
    selected = service.random()
    if selected is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No quotes found")
    return _response(selected)


@router.get("/quotes", response_model=List[QuoteResponse], summary="List all quotes")
def list_quotes(
    service: QuoteService = Depends(get_quote_service),
    current_user: UserInternal = Depends(require_permission("quotes:read")),
):
    """Return list of all registered quotes."""
    return [_response(q) for q in service.list()]


@router.post("/quotes", response_model=QuoteResponse, summary="Add a new quote")
def create_quote(
    payload: QuoteCreate,
    service: QuoteService = Depends(get_quote_service),
    current_user: UserInternal = Depends(require_permission("quotes:manage")),
):
    """Add a new quote to collection."""
    return _response(service.create(payload.quote, payload.author, payload.category))

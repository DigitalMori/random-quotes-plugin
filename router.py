import random
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.plugins.random_quotes.models import QuoteORM
from app.core.permissions import get_current_user, require_permission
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


INITIAL_QUOTES = [
    {"quote": "Simplicity is the soul of efficiency.", "author": "Austin Freeman", "category": "tech"},
    {"quote": "Make it work, make it right, make it fast.", "author": "Kent Beck", "category": "tech"},
    {"quote": "Zen is not a state of mind, it is a way of code.", "author": "ZenShop Philosophy", "category": "zen"},
    {"quote": "Quality is not an act, it is a habit.", "author": "Aristotle", "category": "wisdom"},
    {"quote": "The best error message is the one that never shows up.", "author": "Thomas Fuchs", "category": "tech"},
    {"quote": "Code is like humor. When you have to explain it, it's bad.", "author": "Cory House", "category": "tech"},
    {"quote": "Premature optimization is the root of all evil.", "author": "Donald Knuth", "category": "tech"},
    {"quote": "In simplicity, we find elegance and speed.", "author": "Zen Master", "category": "zen"},
]


def seed_initial_quotes_if_empty(db: Session):
    """Seed sample quotes if database table is empty."""
    try:
        count = db.query(QuoteORM).count()
        if count == 0:
            for q in INITIAL_QUOTES:
                db.add(QuoteORM(quote=q["quote"], author=q["author"], category=q["category"]))
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Error seeding quotes: {exc}")


@router.get("/quote", response_model=QuoteResponse, summary="Get a random quote")
def get_random_quote(
    db: Session = Depends(get_db),
    current_user: UserInternal = Depends(require_permission("quotes:read")),
):
    """Return a single random quote from database."""
    seed_initial_quotes_if_empty(db)
    quotes = db.query(QuoteORM).all()
    if not quotes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No quotes found")
    selected = random.choice(quotes)
    return QuoteResponse(
        id=selected.id,
        quote=selected.quote,
        author=selected.author,
        category=selected.category,
    )


@router.get("/quotes", response_model=List[QuoteResponse], summary="List all quotes")
def list_quotes(
    db: Session = Depends(get_db),
    current_user: UserInternal = Depends(require_permission("quotes:read")),
):
    """Return list of all registered quotes."""
    seed_initial_quotes_if_empty(db)
    quotes = db.query(QuoteORM).all()
    return [
        QuoteResponse(id=q.id, quote=q.quote, author=q.author, category=q.category)
        for q in quotes
    ]


@router.post("/quotes", response_model=QuoteResponse, summary="Add a new quote")
def create_quote(
    payload: QuoteCreate,
    db: Session = Depends(get_db),
    current_user: UserInternal = Depends(require_permission("quotes:manage")),
):
    """Add a new quote to collection."""
    new_quote = QuoteORM(quote=payload.quote, author=payload.author, category=payload.category)
    db.add(new_quote)
    db.commit()
    db.refresh(new_quote)
    return QuoteResponse(
        id=new_quote.id,
        quote=new_quote.quote,
        author=new_quote.author,
        category=new_quote.category,
    )

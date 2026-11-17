"""Quote storage and use cases of the Random Quotes plugin (repository + service, SRP / DIP)."""

import random
from typing import Any, List, Optional

from app.plugins.random_quotes.models import QuoteORM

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


class QuoteRepository:
    def __init__(self, session: Any):
        self._session = session

    def count(self) -> int:
        return self._session.query(QuoteORM).count()

    def all(self) -> List[QuoteORM]:
        return self._session.query(QuoteORM).all()

    def add(self, quote: QuoteORM) -> QuoteORM:
        self._session.add(quote)
        return quote

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def refresh(self, quote: QuoteORM) -> None:
        self._session.refresh(quote)


class QuoteService:
    def __init__(self, repository: QuoteRepository, chooser=random.choice):
        self._repo = repository
        self._choose = chooser

    def seed_if_empty(self) -> None:
        """Seed sample quotes when the table is empty."""
        try:
            if self._repo.count() == 0:
                for q in INITIAL_QUOTES:
                    self._repo.add(QuoteORM(quote=q["quote"], author=q["author"], category=q["category"]))
                self._repo.commit()
        except Exception as exc:
            self._repo.rollback()
            print(f"Error seeding quotes: {exc}")

    def random(self) -> Optional[QuoteORM]:
        self.seed_if_empty()
        quotes = self._repo.all()
        return self._choose(quotes) if quotes else None

    def list(self) -> List[QuoteORM]:
        self.seed_if_empty()
        return self._repo.all()

    def create(self, quote: str, author: str, category: str) -> QuoteORM:
        created = self._repo.add(QuoteORM(quote=quote, author=author, category=category))
        self._repo.commit()
        self._repo.refresh(created)
        return created


def quote_service_for(session: Any) -> QuoteService:
    return QuoteService(QuoteRepository(session))

from abc import ABC, abstractmethod
from typing import ClassVar, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

T = TypeVar("T")


class AbstractRepository(ABC, Generic[T]):
    @abstractmethod
    def get_by_id(self, id: int) -> T | None: ...

    @abstractmethod
    def list_all(self) -> list[T]: ...

    @abstractmethod
    def save(self, instance: T) -> T: ...

    @abstractmethod
    def delete(self, instance: T) -> None: ...


class SQLAlchemyRepository(AbstractRepository[T]):
    model: ClassVar[type]

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, id: int) -> T | None:
        return self.db.execute(
            select(self.model).where(self.model.id == id)
        ).scalar_one_or_none()

    def list_all(self) -> list[T]:
        return list(self.db.execute(select(self.model)).scalars().all())

    def save(self, instance: T) -> T:
        self.db.add(instance)
        self.db.flush()
        instance_id = instance.id
        self.db.commit()
        return self.get_by_id(instance_id)

    def delete(self, instance: T) -> None:
        self.db.delete(instance)
        self.db.commit()
"""
Database operations and connection management
"""
from typing import Type, TypeVar, List
from sqlalchemy import create_engine, func
from sqlalchemy.orm import Session

from .models import Base, Song, Artist
from config import DATABASE_URL, DATABASE_ECHO

T = TypeVar("T", bound=Base) # type: ignore


class Database:
    """Database connection and operations manager"""
    
    def __init__(self):
        self.engine = create_engine(DATABASE_URL, echo=DATABASE_ECHO)
        self.base = Base
        self.session = Session(self.engine)
        
        # Create tables if they don't exist
        Base.metadata.create_all(self.engine)

    def get_all(self, table: Type[T]) -> List[T]:
        """Get all records from a table"""
        return self.session.query(table).all()

    def get_by_id(self, table: Type[T], id: int) -> T:
        """Get a record by ID"""
        if not hasattr(table, 'id'):
            raise ValueError(f"Table {table.__tablename__} does not have an 'id' column.")
        return self.session.query(table).filter(table.id == id).first()

    def get_bulk_by_id(self, table: Type[T], id: List[int]) -> List[T]:
        """Get multiple records by IDs"""
        if not hasattr(table, 'id'):
            raise ValueError(f"Table {table.__tablename__} does not have an 'id' column.")
        return self.session.query(table).filter(table.id.in_(id)).all()

    def get_by_name(self, table: Type[T], name: str) -> T:
        """Get a record by name (fuzzy search)"""
        if not hasattr(table, 'name'):
            raise ValueError(f"Table {table.__tablename__} does not have a 'name' column.")

        search_term = f"%{name.replace(' ', '').lower()}%"
        
        return (
            self.session.query(table)
            .filter(func.replace(func.lower(table.name), ' ', '').like(search_term))
            .first()
        )

    def get_bulk_by_name(self, table: Type[T], name: List[str]) -> List[T]:
        """Get multiple records by names"""
        if not hasattr(table, 'name'):
            raise ValueError(f"Table {table.__tablename__} does not have a 'name' column.")
        return self.session.query(table).filter(table.name.in_(name)).all()

    def get_by_url(self, table: Type[T], url: str) -> T:
        """Get a record by URL"""
        if not hasattr(table, 'url'):
            raise ValueError(f"Table {table.__tablename__} does not have a 'url' column.")
        return self.session.query(table).filter(table.url == url).first()

    def get_bulk_by_url(self, table: Type[T], url: List[str]) -> List[T]:
        """Get multiple records by URLs"""
        if not hasattr(table, 'url'):
            raise ValueError(f"Table {table.__tablename__} does not have a 'url' column.")
        return self.session.query(table).filter(table.url.in_(url)).all()

    def get_or_add_by_name(self, table: Type[T], name: str) -> T:
        """Get a record by name, or create it if it doesn't exist"""
        obj = self.get_by_name(table, name)
        if obj is None:
            obj = table(name=name)
            self.session.add(obj)
            self.session.commit()
        return obj

    def add(self, table: Type[T], obj: T) -> bool:
        """Add a record to the database"""
        if not isinstance(obj, table):
            raise ValueError(f"Object must be an instance of {table.__name__}.")
        self.session.add(obj)
        self.session.commit()
        return True

    def add_bulk(self, table: Type[T], obj: List[T]) -> bool:
        """Add multiple records to the database"""
        if not all(isinstance(o, table) for o in obj):
            raise ValueError(f"All objects must be instances of {table.__name__}.")
        self.session.add_all(obj)
        self.session.commit()
        return True

    def update(self, table: Type[T], obj: T) -> bool:
        """Update a record in the database"""
        if not isinstance(obj, table):
            raise ValueError(f"Object must be an instance of {table.__name__}.")
        self.session.merge(obj)
        self.session.commit()
        return True

    def delete(self, table: Type[T], obj: T) -> bool:
        """Delete a record from the database"""
        if not isinstance(obj, table):
            raise ValueError(f"Object must be an instance of {table.__name__}.")
        self.session.delete(obj)
        self.session.commit()
        return True

    def delete_bulk(self, table: Type[T], obj: List[T]) -> bool:
        """Delete multiple records from the database"""
        if not all(isinstance(o, table) for o in obj):
            raise ValueError(f"All objects must be instances of {table.__name__}.")
        for o in obj:
            self.session.delete(o)
        self.session.commit()
        return True

    def get_dummy(self, table: Type[T]) -> T:
        """Get a dummy record (for testing/default purposes)"""
        if table is Artist or table is Song:
            result = self.session.query(table).first()
            if result is None:
                # Create a dummy record if none exists
                if table is Artist:
                    result = Artist(name="Unknown Artist")
                elif table is Song:
                    result = Song(name="Dummy Song", artist=1, stream_url="", url="", duration=0, platform=1)
                self.session.add(result)
                self.session.commit()
            return result
        else:
            raise ValueError(f"Table {table.__tablename__} is not a valid table for this operation.")
    
    def close(self):
        """Close the database session"""
        self.session.close()
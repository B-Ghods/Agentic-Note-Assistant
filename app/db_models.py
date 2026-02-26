from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional


class UserORM(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index = True, unique=True)


class NoteTagORM(SQLModel, table=True):
    """
    Link table for many-to-many between notes and tags.
    Primary key is (note_id, tag_id) so you cannot attach
    the same tag twice to the same note.
    """
    __tablename__ = "note_tags"

    note_id: int = Field(foreign_key="notes.id", primary_key=True)
    tag_id: int = Field(foreign_key="tags.id", primary_key=True)


class NoteORM(SQLModel, table = True):
    __tablename__ = "notes"

    id: Optional [int] = Field (default=None, primary_key=True)
    title: str = Field(index=True)
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: int = Field(foreign_key="users.id")



class TagORM(SQLModel, table=True):
    __tablename__ = "tags"

    id: Optional[int] = Field (default=None, primary_key=True)
    name: str = Field(index=True)
    user_id: int = Field(foreign_key = "users.id")

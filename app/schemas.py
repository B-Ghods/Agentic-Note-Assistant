from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Generic, TypeVar


class NoteBase(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        description="The title of the note. Must be at least 1 character long.",
    )
    content: str = Field(
        ...,
        min_length=1,
        description="The content of the note. Must be at least 1 character long.",
    )

class NoteCreate(NoteBase):
    """Used for creating/updating notes via POST/PUT."""

    pass

class Note(NoteBase):
    id: int 
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, description="The title of the note. Must be at least 1 character long.") 
    content: Optional[str] = Field(None, min_length=1, description="The content of the note. Must be at least 1 character long.")

T = TypeVar('T')
class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    limit: int
    pages: int

class TagBase(BaseModel):
    name: str = Field(...,min_length=1, max_length=50)

class TagCreate(TagBase):
    pass

class Tag(TagBase):
    id: int 
    model_config = ConfigDict(from_attributes=True)
    user_id: int

# class TagUpdate(BaseModel):
#     name: Optional[str] = Field(None, min_length=1, max_length=50)

# class NoteTagLink(BaseModel):  # Used for assigning tags to notes
#     name: str = Field(..., min_length=1, max_length=50)

# class NoteWithTags(Note):  # Used for getting notes with their tags
#     tags: List[Tag] = Field(default_factory=list)
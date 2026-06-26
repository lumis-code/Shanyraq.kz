from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    username: str
    phone: str
    password: str
    name: str
    city: str


class UserUpdate(BaseModel):
    phone: Optional[str] = None
    name: Optional[str] = None
    city: Optional[str] = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    phone: str
    name: str
    city: str


class Token(BaseModel):
    access_token: str


class ShanyrakCreate(BaseModel):
    type: str
    price: float
    address: str
    area: float
    rooms_count: int
    description: str


class ShanyrakUpdate(BaseModel):
    type: Optional[str] = None
    price: Optional[float] = None
    address: Optional[str] = None
    area: Optional[float] = None
    rooms_count: Optional[int] = None
    description: Optional[str] = None


class ShanyrakOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: str
    price: float
    address: str
    area: float
    rooms_count: int
    description: str
    user_id: int
    total_comments: int


class CommentCreate(BaseModel):
    content: str


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    created_at: datetime
    author_id: int


class CommentsList(BaseModel):
    comments: list[CommentOut]

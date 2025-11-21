from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    date: datetime
    location: Optional[str] = None
    capacity: Optional[int] = 0
    price: float = 0.0

class EventOut(EventCreate):
    id: str = Field(..., alias='_id')

class SubscriptionCreate(BaseModel):
    full_name: str
    email: str
    phone: Optional[str] = None

class AdminLogin(BaseModel):
    username: str
    password: str

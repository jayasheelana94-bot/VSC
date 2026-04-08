from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Message(BaseModel):
    sender: str  # 'customer' or 'agent'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Conversation(BaseModel):
    id: Optional[str] = None
    customer_id: str
    messages: List[Message] = []
    status: str = 'active'  # active, resolved, escalated
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Customer(BaseModel):
    id: str
    name: str
    email: str
    # Add more fields as needed

class Ticket(BaseModel):
    id: Optional[str] = None
    conversation_id: str
    issue: str
    priority: str = 'low'
    assigned_to: Optional[str] = None
    status: str = 'open'
    created_at: datetime = Field(default_factory=datetime.utcnow)
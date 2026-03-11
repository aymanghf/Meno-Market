from typing import Optional, List
from pydantic import BaseModel


class AgentCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    area: Optional[str] = None
    notes: Optional[str] = None


class AgentOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    area: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    name: str
    code: Optional[str] = None
    unit: Optional[str] = None
    default_price: float


class ProductOut(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    unit: Optional[str] = None
    default_price: float

    class Config:
        from_attributes = True


class InvoiceItemCreate(BaseModel):
    product_id: int
    quantity: float
    unit_price: float


class InvoiceCreate(BaseModel):
    agent_id: int
    payment_type: str = "credit"
    notes: Optional[str] = None
    items: List[InvoiceItemCreate]


class PaymentCreate(BaseModel):
    agent_id: int
    amount: float
    notes: Optional[str] = None

class AgentUpdate(BaseModel):
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    area: Optional[str] = None
    notes: Optional[str] = None


class ProductUpdate(BaseModel):
    name: str
    code: Optional[str] = None
    unit: Optional[str] = None
    default_price: float

class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str
    role: str = "employee"


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    is_active: int

    class Config:
        from_attributes = True
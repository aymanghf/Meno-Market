from fastapi import HTTPException
from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from sqlalchemy.orm import Session
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
from . import models, schemas

from . import models, schemas

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate):
    existing_user = get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="اسم المستخدم موجود بالفعل")

    db_user = models.User(
        username=user.username,
        password=hash_password(user.password),
        full_name=user.full_name,
        role=user.role,
        is_active=1
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = db.query(models.User).filter(
        models.User.username == username,
        models.User.is_active == 1
    ).first()

    if not user:
        return None

    try:
        if verify_password(password, user.password):
            return user
        return None
    except UnknownHashError:
        if user.password == password:
            user.password = hash_password(password)
            db.commit()
            db.refresh(user)
            return user
        return None


def get_users(db: Session):
    return db.query(models.User).all()


def delete_user(db: Session, user_id: int, current_username: str = None):
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")

    if current_username and user.username == current_username:
        raise HTTPException(status_code=400, detail="لا يمكنك حذف حسابك الحالي")

    db.delete(user)
    db.commit()


def get_agents(db: Session):
    return db.query(models.Agent).all()


def get_products(db: Session):
    return db.query(models.Product).all()


def create_agent(db: Session, agent: schemas.AgentCreate):
    db_agent = models.Agent(**agent.model_dump())
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    return db_agent


def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


from datetime import datetime
from fastapi import HTTPException


def get_agent_balance(db: Session, agent_id: int):
    total_invoices = db.query(models.Invoice).filter(
        models.Invoice.agent_id == agent_id,
        models.Invoice.payment_type == "credit"
    ).all()

    total_payments = db.query(models.Payment).filter(
        models.Payment.agent_id == agent_id
    ).all()

    debit = sum(inv.total_amount for inv in total_invoices)
    credit = sum(pay.amount for pay in total_payments)

    return {
        "agent_id": agent_id,
        "total_debit": debit,
        "total_credit": credit,
        "balance": debit - credit
    }


def get_agent_statement(db: Session, agent_id: int):
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="المندوب غير موجود")

    invoices = db.query(models.Invoice).filter(
        models.Invoice.agent_id == agent_id,
        models.Invoice.payment_type == "credit"
    ).all()

    payments = db.query(models.Payment).filter(
        models.Payment.agent_id == agent_id
    ).all()

    movements = []

    for invoice in invoices:
        movements.append({
            "date": invoice.created_at,
            "type": "invoice",
            "agent_name": agent.name,
            "description": f"فاتورة رقم {invoice.id}",
            "debit": invoice.total_amount,
            "credit": 0,
            "amount": invoice.total_amount
        })

    for payment in payments:
        movements.append({
            "date": payment.created_at,
            "type": "payment",
            "agent_name": agent.name,
            "description": f"سداد رقم {payment.id}",
            "debit": 0,
            "credit": payment.amount,
            "amount": payment.amount
        })

    movements.sort(key=lambda x: x["date"] or datetime.min)

    balance = 0
    statement = []

    for move in movements:
        balance += move["debit"]
        balance -= move["credit"]

        statement.append({
            "date": move["date"],
            "type": move["type"],
            "agent_name": move["agent_name"],
            "description": move["description"],
            "debit": move["debit"],
            "credit": move["credit"],
            "amount": move["amount"],
            "balance": balance
        })

    total_debit = sum(item["debit"] for item in statement)
    total_credit = sum(item["credit"] for item in statement)

    return {
        "agent_id": agent_id,
        "agent_name": agent.name,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "final_balance": balance,
        "movements": statement
    }


def get_recent_movements(db: Session, limit: int = 10):
    invoices = db.query(models.Invoice).all()
    payments = db.query(models.Payment).all()

    movements = []

    for invoice in invoices:
        agent = db.query(models.Agent).filter(models.Agent.id == invoice.agent_id).first()
        movements.append({
            "date": invoice.created_at,
            "type": "invoice",
            "agent_name": agent.name if agent else "غير معروف",
            "description": f"فاتورة رقم {invoice.id}",
            "amount": invoice.total_amount
        })

    for payment in payments:
        agent = db.query(models.Agent).filter(models.Agent.id == payment.agent_id).first()
        movements.append({
            "date": payment.created_at,
            "type": "payment",
            "agent_name": agent.name if agent else "غير معروف",
            "description": f"سداد رقم {payment.id}",
            "amount": payment.amount
        })

    movements.sort(key=lambda x: x["date"] or datetime.min, reverse=True)
    return movements[:limit]
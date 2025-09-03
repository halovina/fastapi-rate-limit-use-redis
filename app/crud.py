from sqlalchemy.orm import Session
from . import models, schemas

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_transaction(db: Session, user_id: int, amount: float, status: str):
    db_transaction = models.Transaction(
        user_id=user_id,
        amount=amount,
        status=status
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

def update_user_balance(db: Session, user: models.User, amount: float):
    user.balance += amount
    db.commit()
    db.refresh(user)
    return user
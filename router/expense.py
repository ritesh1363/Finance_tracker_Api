from datetime import datetime,timedelta,timezone
from calendar import monthrange

from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select,func
from sqlalchemy.orm import Session

from database import get_db
from models import transactions,users
from schema import TransactionCreate
from security import get_current_user

router=APIRouter(prefix="/transactions",tags=["Expenses"])
@router.post("/add")
def create_transactions(transaction:TransactionCreate,
                        current_user:users=Depends(get_current_user),
                        db:Session=Depends(get_db)
                        ):
    new_transaction=transactions(
        amount=transaction.amount,
        type=transaction.type,
        category=transaction.category,
        description=transaction.description,
        user_id=current_user.id
    )

    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)

    return{
        "messege":"Transaction added successfully",
        "Transaction_id":new_transaction.id
    }

@router.get("/all")
def get_all_transactions(current_user:users=Depends(get_current_user),
                         db:Session=Depends(get_db)
                         ):
    all_transactions=db.execute(select(transactions).where(transactions.user_id==current_user.id)).scalars().all()

    return all_transactions

@router.delete("{transaction_id}")
def delete_transaction(
    transaction_id:int,
    current_user:users=Depends(get_current_user),
    db:Session=Depends(get_db)
):
    transactions_record=db.execute(select(transactions).where(transactions.id==transaction_id,transactions.user_id==current_user.id)).scalar_one_or_none()
    if not transactions_record:
        raise HTTPException(
            status_code=404,detail="Transaction not found"
        )

    db.delete(transactions_record)
    db.commit()
    return{
        "messege":"Transaction deleted successfully"
    }

@router.get("/analytics/monthly")
def monthly_summary(
    year: int,
    month: int,
    current_user: users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    start_date = datetime(year, month, 1)
    last_date = monthrange(year, month)[1]
    end_date = datetime(year, month, last_date, 23, 59, 59)

    income = db.scalar(
        select(func.sum(transactions.amount)).where(
            transactions.user_id == current_user.id,
            transactions.type == "Income",
            transactions.created_at >= start_date,
            transactions.created_at <= end_date
        )
    )

    expense = db.scalar(
        select(func.sum(transactions.amount)).where(
            transactions.user_id == current_user.id,
            transactions.type == "Expense",
            transactions.created_at >= start_date,
            transactions.created_at <= end_date
        )
    )

    return {
        "month": f"{year}-{month:02d}",
        "total_income": income or 0,
        "total_expense": expense or 0,
        "balance": (income or 0) - (expense or 0)
    }

@router.get("/analytics/category")
def category_analytics(
    current_user:users=Depends(get_current_user),
    db:Session=Depends(get_db)
):
    results=db.execute(
        select(
            transactions.category,
            func.sum(transactions.amount).label("total")
        )
        .where(
            transactions.user_id==current_user.id,
            transactions.type == "Expense"
        )
        .group_by(transactions.category)
    ).all()

    return{
        category:float(total)
        for category,total in results
    }

@router.get("/analytics/top-category")
def top_catrgory(
    current_user:users=Depends(get_current_user),
    db:Session=Depends(get_db)
):
    results=db.execute(
        select(
            transactions.category,
            func.sum(transactions.amount).label("total")
        )
        .where(
            transactions.user_id==current_user.id,
            transactions.type == "Expense"
        )
        .group_by(transactions.category)
        .order_by(func.sum(transactions.amount).desc())
        .limit(1)
    ).first()

    if not results:
        return{
            "messege":"no expense found "
        }
    return{
        "Highest_expense_category":results.category,
        "amount":results.total
    }
from decimal import Decimal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from shared.database import Base, engine, get_db
from shared.models import Account, Transaction


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Cash Withdrawal Microservice",
    version="1.0.0",
    description="Processes cash withdrawals from active bank accounts.",
)


class WithdrawalRequest(BaseModel):
    account_number: str = Field(min_length=1, max_length=30)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class WithdrawalResponse(BaseModel):
    transaction_id: str
    account_number: str
    withdrawn_amount: Decimal
    new_balance: Decimal
    status: str
    message: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "service": "withdrawal-service",
        "status": "UP",
    }


@app.post(
    "/withdraw",
    response_model=WithdrawalResponse,
    status_code=status.HTTP_200_OK,
)
def withdraw_cash(
    request: WithdrawalRequest,
    db: Session = Depends(get_db),
) -> WithdrawalResponse:
    account = db.scalar(
        select(Account).where(
            Account.account_number == request.account_number
        )
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found.",
        )

    if account.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only active accounts can make withdrawals.",
        )

    current_balance = Decimal(account.balance)

    if request.amount > current_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient balance.",
        )

    account.balance = current_balance - request.amount

    transaction = Transaction(
        transaction_id=str(uuid4()),
        account_number=account.account_number,
        transaction_type="WITHDRAWAL",
        amount=request.amount,
        balance_after=account.balance,
        status="SUCCESS",
    )

    try:
        db.add(transaction)
        db.commit()
        db.refresh(account)
    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The withdrawal could not be completed.",
        )

    return WithdrawalResponse(
        transaction_id=transaction.transaction_id,
        account_number=account.account_number,
        withdrawn_amount=request.amount,
        new_balance=account.balance,
        status="SUCCESS",
        message="Cash withdrawn successfully.",
    )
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
    title="Cash Deposit Microservice",
    version="1.0.0",
    description="Accepts cash deposits for active bank accounts.",
)


class DepositRequest(BaseModel):
    account_number: str = Field(min_length=1, max_length=30)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class DepositResponse(BaseModel):
    transaction_id: str
    account_number: str
    deposited_amount: Decimal
    new_balance: Decimal
    status: str
    message: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"service": "deposit-service", "status": "UP"}


@app.post(
    "/deposit",
    response_model=DepositResponse,
    status_code=status.HTTP_200_OK,
)
def deposit_cash(
    request: DepositRequest,
    db: Session = Depends(get_db),
) -> DepositResponse:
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
            detail="Only active accounts can receive deposits.",
        )

    account.balance = Decimal(account.balance) + request.amount

    transaction = Transaction(
        transaction_id=str(uuid4()),
        account_number=account.account_number,
        transaction_type="DEPOSIT",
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
            detail="The deposit could not be completed.",
        )

    return DepositResponse(
        transaction_id=transaction.transaction_id,
        account_number=account.account_number,
        deposited_amount=request.amount,
        new_balance=account.balance,
        status="SUCCESS",
        message="Cash deposited successfully.",
    )

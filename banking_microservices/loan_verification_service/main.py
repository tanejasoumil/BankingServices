from datetime import datetime
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from shared.database import Base, engine, get_db
from shared.models import LoanApplication


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Loan Verification Microservice",
    version="1.0.0",
    description="Verifies pending loan applications.",
)


class LoanVerificationRequest(BaseModel):
    loan_application_id: str = Field(
        min_length=1,
        max_length=36,
    )


class LoanVerificationResponse(BaseModel):
    loan_application_id: str
    customer_id: str
    verification_status: str
    verification_reason: str
    requested_amount: Decimal
    annual_income: Decimal
    credit_score: int
    employment_status: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "service": "loan-verification-service",
        "status": "UP",
    }


@app.post(
    "/loan/verify",
    response_model=LoanVerificationResponse,
    status_code=status.HTTP_200_OK,
)
def verify_loan(
    request: LoanVerificationRequest,
    db: Session = Depends(get_db),
) -> LoanVerificationResponse:
    loan_application = db.scalar(
        select(LoanApplication).where(
            LoanApplication.loan_application_id
            == request.loan_application_id
        )
    )

    if loan_application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan application not found.",
        )

    if loan_application.application_status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This loan application has already been verified. "
                f"Current status: {loan_application.application_status}"
            ),
        )

    requested_amount = Decimal(
        loan_application.requested_amount
    )
    annual_income = Decimal(
        loan_application.annual_income
    )

    rejection_reasons: list[str] = []

    if loan_application.credit_score < 650:
        rejection_reasons.append(
            "Credit score is below the minimum requirement of 650."
        )

    if loan_application.employment_status == "UNEMPLOYED":
        rejection_reasons.append(
            "Applicant must be employed, self-employed, or retired."
        )

    maximum_allowed_amount = annual_income * Decimal("0.50")

    if requested_amount > maximum_allowed_amount:
        rejection_reasons.append(
            "Requested amount exceeds 50% of annual income."
        )

    if rejection_reasons:
        decision = "REJECTED"
        reason = " ".join(rejection_reasons)
    else:
        decision = "APPROVED"
        reason = (
            "Applicant satisfies the credit, employment, "
            "and affordability requirements."
        )

    loan_application.application_status = decision
    loan_application.verification_reason = reason
    loan_application.updated_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(loan_application)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The loan application could not be verified.",
        )

    return LoanVerificationResponse(
        loan_application_id=(
            loan_application.loan_application_id
        ),
        customer_id=loan_application.customer_id,
        verification_status=loan_application.application_status,
        verification_reason=(
            loan_application.verification_reason
        ),
        requested_amount=loan_application.requested_amount,
        annual_income=loan_application.annual_income,
        credit_score=loan_application.credit_score,
        employment_status=loan_application.employment_status,
    )
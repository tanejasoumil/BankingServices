from decimal import Decimal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from shared.database import Base, engine, get_db
from shared.models import LoanApplication


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Loan Application Microservice",
    version="1.0.0",
    description="Accepts and stores customer loan applications.",
)


ALLOWED_LOAN_TYPES = {
    "PERSONAL",
    "HOME",
    "AUTO",
    "EDUCATION",
}

ALLOWED_EMPLOYMENT_STATUSES = {
    "EMPLOYED",
    "SELF_EMPLOYED",
    "UNEMPLOYED",
    "RETIRED",
}


class LoanApplicationRequest(BaseModel):
    customer_id: str = Field(
        min_length=1,
        max_length=30,
    )

    loan_type: str = Field(
        min_length=1,
        max_length=30,
    )

    requested_amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    annual_income: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    credit_score: int = Field(
        ge=300,
        le=850,
    )

    employment_status: str = Field(
        min_length=1,
        max_length=30,
    )

    @field_validator("customer_id")
    @classmethod
    def clean_customer_id(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("loan_type")
    @classmethod
    def validate_loan_type(cls, value: str) -> str:
        cleaned_value = value.strip().upper()

        if cleaned_value not in ALLOWED_LOAN_TYPES:
            allowed_values = ", ".join(sorted(ALLOWED_LOAN_TYPES))
            raise ValueError(
                f"Loan type must be one of: {allowed_values}"
            )

        return cleaned_value

    @field_validator("employment_status")
    @classmethod
    def validate_employment_status(cls, value: str) -> str:
        cleaned_value = value.strip().upper()

        if cleaned_value not in ALLOWED_EMPLOYMENT_STATUSES:
            allowed_values = ", ".join(
                sorted(ALLOWED_EMPLOYMENT_STATUSES)
            )

            raise ValueError(
                "Employment status must be one of: "
                f"{allowed_values}"
            )

        return cleaned_value


class LoanApplicationResponse(BaseModel):
    loan_application_id: str
    customer_id: str
    loan_type: str
    requested_amount: Decimal
    annual_income: Decimal
    credit_score: int
    employment_status: str
    application_status: str
    message: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "service": "loan-application-service",
        "status": "UP",
    }


@app.post(
    "/loan/apply",
    response_model=LoanApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def apply_for_loan(
    request: LoanApplicationRequest,
    db: Session = Depends(get_db),
) -> LoanApplicationResponse:
    loan_application = LoanApplication(
        loan_application_id=str(uuid4()),
        customer_id=request.customer_id,
        loan_type=request.loan_type,
        requested_amount=request.requested_amount,
        annual_income=request.annual_income,
        credit_score=request.credit_score,
        employment_status=request.employment_status,
        application_status="PENDING",
        verification_reason=None,
    )

    try:
        db.add(loan_application)
        db.commit()
        db.refresh(loan_application)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The loan application could not be submitted.",
        )

    return LoanApplicationResponse(
        loan_application_id=loan_application.loan_application_id,
        customer_id=loan_application.customer_id,
        loan_type=loan_application.loan_type,
        requested_amount=loan_application.requested_amount,
        annual_income=loan_application.annual_income,
        credit_score=loan_application.credit_score,
        employment_status=loan_application.employment_status,
        application_status=loan_application.application_status,
        message="Loan application submitted successfully.",
    )
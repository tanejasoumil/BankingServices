from decimal import Decimal

from sqlalchemy import select

from shared.database import Base, SessionLocal, engine
from shared.models import Account


def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        existing_account = db.scalar(
            select(Account).where(Account.account_number == "ACC1001")
        )

        if existing_account is None:
            db.add(
                Account(
                    account_number="ACC1001",
                    customer_name="Demo Customer",
                    balance=Decimal("10000.00"),
                    status="ACTIVE",
                )
            )
            db.commit()
            print("Created sample account ACC1001 with balance 10000.00.")
        else:
            print("Sample account ACC1001 already exists.")


if __name__ == "__main__":
    initialize_database()

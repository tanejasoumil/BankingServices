# Banking Backend Microservices

## Project Overview

This project implements a Banking Backend using a Microservice Architecture in Python.

The system provides four independent REST APIs:

1. Cash Deposit
2. Cash Withdrawal
3. Loan Application
4. Loan Verification

Each microservice runs independently on a separate port while sharing a common SQLite database.

---

## Technology Stack

- Python 3.x
- FastAPI
- SQLAlchemy
- SQLite
- Uvicorn
- Postman

---

## Project Structure

```
banking_microservices
│
├── deposit_service
│   └── main.py
│
├── withdrawal_service
│   └── main.py
│
├── loan_application_service
│   └── main.py
│
├── loan_verification_service
│   └── main.py
│
├── shared
│   ├── database.py
│   ├── models.py
│   └── init_db.py
│
├── banking.db
├── requirements.txt
└── README.md
```

---

## Installation

Create a virtual environment

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create the database

```bash
python -m shared.init_db
```

---

## Run the Services

### Deposit Service

```bash
uvicorn deposit_service.main:app --reload --port 8001
```

### Withdrawal Service

```bash
uvicorn withdrawal_service.main:app --reload --port 8002
```

### Loan Application Service

```bash
uvicorn loan_application_service.main:app --reload --port 8003
```

### Loan Verification Service

```bash
uvicorn loan_verification_service.main:app --reload --port 8004
```

---

## REST Endpoints

### Deposit

POST

```
http://127.0.0.1:8001/deposit
```

### Withdrawal

POST

```
http://127.0.0.1:8002/withdraw
```

### Loan Application

POST

```
http://127.0.0.1:8003/loan/apply
```

### Loan Verification

POST

```
http://127.0.0.1:8004/loan/verify
```

---

## Health Endpoints

```
GET /health
```

Available on all four services.

---

## Sample Deposit Request

```json
{
    "account_number":"ACC1001",
    "amount":500
}
```

---

## Sample Withdrawal Request

```json
{
    "account_number":"ACC1001",
    "amount":300
}
```

---

## Sample Loan Application

```json
{
    "customer_id":"CUST101",
    "loan_type":"PERSONAL",
    "requested_amount":200000,
    "annual_income":600000,
    "credit_score":750,
    "employment_status":"EMPLOYED"
}
```

---

## Sample Loan Verification

```json
{
    "loan_application_id":"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

---

## Business Rules

### Deposit

- Account must exist
- Deposit amount must be greater than zero

### Withdrawal

- Account must exist
- Account must be active
- Withdrawal amount must be greater than zero
- Sufficient balance required

### Loan Application

- Credit score between 300 and 850
- Supported loan types:
    - PERSONAL
    - HOME
    - AUTO
    - EDUCATION

### Loan Verification

Approval Rules

- Credit score >= 650
- Applicant must not be unemployed
- Requested amount <= 50% of annual income

---

## Testing

All APIs were tested using Postman.

---

## Author

Soumil Taneja
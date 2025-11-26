# B2B Billing System (Django + DRF)

This project is a B2B mobile charging system implemented in Django and Django REST Framework.

It models:

- **Sellers** with an account balance
- **Credit requests** that are approved by an admin and applied exactly once
- **Billing transactions** that:
  - charge a seller’s balance
  - add credit to a phone number
  - are fully logged for accounting
- **Phone numbers** with their current credit

The main goals are:

- Correct, auditable accounting
- No negative balances
- Safety under concurrent / parallel load (race-condition safe)
- Clear API with Swagger documentation

---

## Features

- Seller accounts with non-negative balances
- Credit request lifecycle:
  - Seller creates a request
  - Admin approves and applies it atomically
- Billing API:
  - Deducts from seller balance
  - Increases phone number credit
  - Writes ledger entries
- Accounting consistency:
  - Seller balance must equal sum(credits) − sum(debits)
- Concurrency-safe implementation with:
  - `transaction.atomic`
  - `select_for_update`
  - `F()` expressions
- Swagger UI (`/swagger/`) and ReDoc (`/redoc/`)
- Test suite:
  - Case test: multiple sellers, credit requests, and 1000+ billings
  - Parallel tests for concurrent billing under load

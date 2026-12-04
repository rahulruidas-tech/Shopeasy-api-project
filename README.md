# 🛒 ShopEasy API

A REST API for managing products, customers, orders and inventory using Python and PostgreSQL with MVC architecture.

## 🛠️ Tech Stack

Python · PostgreSQL · psycopg2 · http.server · python-dotenv · Requests

## ✨ Features

- Product and customer CRUD operations, search and filtering.
- Order creation, delivery and cancellation.
- Automatic stock updates and transaction-safe order processing.
- JSON responses, input validation and error handling.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[API Client] --> B[HTTP Server]
    B --> C[Router]
    C --> D[Controllers]
    D --> E[Models]
    E <--> F[(PostgreSQL)]
    E --> D
    D --> G[Views]
    G --> H[JSON Response]
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef purple fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef green fill:#dcfce7,stroke:#16a34a,color:#14532d
    class A,B,C blue
    class D,E,G purple
    class F,H green
```

## 🗄️ Database Relationships

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : references
```

## 📁 Project Structure

```text
shopeasy-api-main/
├── src/
│   ├── controllers/
│   ├── models/
│   ├── views/
│   ├── config.py
│   ├── db.py
│   ├── errors.py
│   ├── http_utils.py
│   ├── router.py
│   └── validators.py
├── .gitignore
├── sample.env
├── requirements.txt
├── server.py
├── test_api.py
└── README.md
```

## 🚀 Getting Started

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Create the PostgreSQL database `shopeasy` and initialize the four project tables.
3. Copy `sample.env` to `.env` and configure your local database credentials.
4. Start the server:

```bash
python server.py
```

API base URL: `http://localhost:8000`

## 🔗 API Endpoints

| Resource | Methods | Path |
|---|---|---|
| Health | GET | `/health` |
| Products | GET, POST | `/products` |
| Product | GET, PATCH, DELETE | `/products/{id}` |
| Customers | GET, POST | `/customers` |
| Customer | GET, PATCH, DELETE | `/customers/{id}` |
| Orders | GET, POST | `/orders` |
| Order | GET, PATCH, DELETE | `/orders/{id}` |
| Order items | GET | `/orders/{id}/items` |

## 📦 Order Lifecycle

```mermaid
flowchart LR
    A[Pending] --> B[Delivered]
    A --> C[Cancelled]
    C --> D[Deleted]
    style A fill:#fef3c7,stroke:#d97706,color:#78350f
    style B fill:#dcfce7,stroke:#16a34a,color:#14532d
    style C fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    style D fill:#e2e8f0,stroke:#64748b,color:#1e293b
```

## ✅ Testing

Run in a separate terminal while the server is running:

```bash
python test_api.py --all
```

**Recorded result: 63 passed · 0 failed · 0 skipped.**

Additional manual checks passed for multi-product order rejection with unchanged stock and successful order delivery.

## 🔒 Security

Keep `.env` private and excluded from Git. Use `sample.env` for sharing configuration examples. This project is intended for local development and demonstration.

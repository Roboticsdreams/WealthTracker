# WealthTracker - Technical Design Specification

## 1. Executive Summary
**WealthTracker** is a comprehensive, production-grade personal finance and asset management application designed to track expenses, bank accounts, investments, and more. It aims for a seamless cross-platform experience (Mobile + Web) with robust backend security and advanced analytics.

## 2. System Architecture

### Technology Stack Selection
*   **Frontend**: **Flutter** (Mobile: Android/iOS, Web: Desktop/Browser).
    *   *Justification*: Single codebase for all platforms, high performance rendering (Impeller), excellent ecosystem for charts (fl_chart) and local database (Isar/SQL).
*   **Backend**: **FastAPI** (Python).
    *   *Justification*: High performance (Starlette), native support for async/await, and **crucial advantage in Data Analytics & AI** (Pandas, NumPy for financial reports, Scikit-learn for future anomaly detection).
*   **Database**: **PostgreSQL**.
    *   *Justification*: The gold standard for financial data. ACID compliance, strong relational integrity, excellent support for complex queries (CTEs, Window Functions for running balances), and JSONB support for flexible asset attributes.
*   **Authentication**: **JWT** (JSON Web Tokens) with Access/Refresh flow.
*   **Infrastructure**: Docker, Nginx (Reverse Proxy).

### High-Level Architecture Diagram
```mermaid
graph TD
    subgraph Client [Client Component (Flutter)]
        MobileApp[Mobile App (iOS/Android)]
        WebApp[Web Portal]
        LocalDB[(Local Cache - SQLite/Drift)]
    end

    subgraph Cloud [Cloud / Backend Infrastructure]
        LB[Load Balancer / Nginx]
        API[FastAPI Backend Server]
        Auth[Auth Service (OAuth2 / JWT)]
        Scheduler[Task Scheduler (Celery/APScheduler)]
    end

    subgraph Data [Data Layer]
        Postgres[(PostgreSQL Primary DB)]
        Redis[(Redis Cache & Queue)]
    end

    subgraph External [External Services]
        BankAPIs[Bank Statement Parsers]
        MarketData[Market Data (Yahoo Finance/AlphaVantage)]
    end

    MobileApp -->|HTTPS/REST| LB
    WebApp -->|HTTPS/REST| LB
    LB --> API
    API --> Postgres
    API --> Redis
    API --> MarketData
    Scheduler -->|Cron Jobs| API
    Scheduler -->|Price Updates| MarketData
    MobileApp <-->|Sync| LocalDB
```

## 3. Database Schema (ERD)
Designed for `PostgreSQL`. Key features: Relational integrity, Audit trails, Partitioning support.

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : "owns"
    USERS ||--o{ CATEGORIES : "defines"
    ACCOUNTS ||--o{ TRANSACTIONS : "contains"
    CATEGORIES ||--o{ TRANSACTIONS : "classifies"
    USERS ||--o{ ASSETS : "owns"
    ASSETS ||--o{ ASSET_PRICES : "has history"
    USERS ||--o{ BUDGETS : "sets"

    USERS {
        uuid id PK
        string email UK
        string password_hash
        string currency_code "default: USD"
        timestamp created_at
    }

    ACCOUNTS {
        uuid id PK
        uuid user_id FK
        string name
        enum type "BANK, CASH, CREDIT_CARD"
        decimal balance
        string currency
        boolean is_active
    }

    CATEGORIES {
        uuid id PK
        uuid user_id FK
        string name
        uuid parent_id FK "Self-referencing for hierarchy"
        enum type "INCOME, EXPENSE"
        string icon
    }

    TRANSACTIONS {
        uuid id PK
        uuid account_id FK
        uuid category_id FK
        decimal amount
        timestamp transaction_date
        string note
        jsonb metadata "For split details, tags"
        enum status "CLEARED, PENDING"
        timestamp created_at
    }

    ASSETS {
        uuid id PK
        uuid user_id FK
        string name
        enum type "STOCK, REAL_ESTATE, GOLD, CRYPTO"
        decimal quantity
        string symbol "For stocks"
        jsonb details "Policy No, Reg No, etc."
    }

    ASSET_PRICES {
        uuid id PK
        uuid asset_id FK
        decimal price
        timestamp recorded_at
    }
```

## 4. Project Structure

### Backend (FastAPI)
Standard distinct-layer architecture (Domain-Driven Design inspired).
```text
backend/
├── app/
│   ├── api/                # API Route Controllers
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── transactions.py
│   │   │   └── assets.py
│   ├── core/               # Config, Security, Database setup
│   │   ├── config.py
│   │   └── security.py
│   ├── crud/               # Database Access Layer (CRUD operations)
│   ├── models/             # SQLAlchemy / SQLModel definitions
│   ├── schemas/            # Pydantic Models (Request/Response DTOs)
│   ├── services/           # Business Logic (Tax calcs, Report generation)
│   └── utils/              # Helpers
├── alembic/                # DB Migrations
├── tests/                  # Pytest
├── requirements.txt
├── Dockerfile
└── main.py                 # App Entrypoint
```

### Frontend (Flutter)
Feature-based folder structure for scalability.
```text
lib/
├── core/
│   ├── theme/
│   ├── network/            # Dio/Http clients
│   ├── storage/            # SecureStorage, Hive/Drift
│   └── utils/
├── features/
│   ├── auth/
│   │   ├── data/
│   │   ├── domain/
│   │   └── presentation/   # Widgets, BLOCs/Providers
│   ├── dashboard/
│   ├── transactions/
│   ├── investments/
│   └── reports/
├── l10n/                   # Localization
├── main.dart
└── routes.dart             # GoRouter definitions
```

## 5. Key Implementation Details

### Security
*   **Passwords**: Argon2 hashing.
*   **Session**: Short-lived JWT Access Token (15m) + Long-lived Refresh Token (7d) stored in Secure Storage.
*   **API**: Rate limiting (Redis), CORS strict policies.

### Reporting Engine (SQL Strategy)
Reports shouldn't be calculated in Python memory if possible. Use SQL Power:
*   **Running Balance**: `SUM(amount) OVER (PARTITION BY account_id ORDER BY date)`
*   **Monthly Aggregates**: `DATE_TRUNC('month', transaction_date)`
*   **Performance**: Create Materialized Views for heavy reports (e.g., Annual Net Worth) and refresh via Cron.

### Stock/Asset Tracking
*   **Live Prices**: Background job (Celery) fetches prices every 15 mins for active symbols.
*   **History**: Store daily close prices to calculate XIRR/CAGR locally.

## 6. Next Steps
1.  Initialize Git Repository.
2.  Set up Docker Compose (Postgres + Redis).
3.  Initialize FastAPI project structure.
4.  Create User Authentication Module.
5.  Set up Flutter Base Project.

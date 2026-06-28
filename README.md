# E-Commerce Product Catalog API

A scalable, asynchronous REST API for managing an online storefront product catalog. Built using **FastAPI**, **SQLAlchemy ORM (Async)**, and **PostgreSQL**.

Features include relational data integrity, automatic database seeding, and an advanced search/filter/sort/pagination mechanism.

---

## 🚀 Key Features

*   **Asynchronous Database Operations**: Utilizes `asyncio`, `create_async_engine`, and `asyncpg` for non-blocking I/O.
*   **Relational Database Mapping**: Parent-child relationship between Categories and Products with cascade-on-delete behavior.
*   **Automatic Seed Data**: Populates categories (Electronics, Books, Clothing) and sample products upon startup if the database is empty.
*   **Advanced Filtering & Querying**:
    *   **Keyword search**: Substring search within product names and descriptions.
    *   **Price bounds**: Filter items between `min_price` and `max_price`.
    *   **Category filtering**: Retrieve products belonging to a specific Category ID.
    *   **Dynamic Sorting**: Sort results by any database attribute (`id`, `name`, `price`, or `stock`) in ascending (`asc`) or descending (`desc`) order.
    *   **Pagination**: Limit-based pagination returning structural metadata (`total`, `page`, `limit`).

---

## 📁 File Structure

```bash
ECommerceProductCatalogApi/
├── crud.py          # Asynchronous database query operations (CRUD)
├── database.py      # SQLAlchemy async engine, session management, and dependencies
├── main.py          # FastAPI application routing, startup seeding, and middleware
├── models.py        # SQLAlchemy relational schema models (Category, Product)
├── requirements.txt # Project dependencies
├── run.py           # Entry point file to launch the Uvicorn ASGI server
└── schemas.py       # Pydantic v2 schemas for request validation & response serialization
```

---

## 📊 Database Schema

```mermaid
erDiagram
    CATEGORIES {
        int id PK
        string name UK
        string description
    }
    PRODUCTS {
        int id PK
        string name
        string description
        float price
        int stock
        int category_id FK
    }
    CATEGORIES ||--o{ PRODUCTS : "has"
```

### 1. Category Table (`categories`)
*   `id`: Primary Key (Integer)
*   `name`: Unique String, Indexed
*   `description`: Nullable String

### 2. Product Table (`products`)
*   `id`: Primary Key (Integer)
*   `name`: String, Indexed
*   `description`: Nullable String
*   `price`: Float
*   `stock`: Integer (Default: 0)
*   `category_id`: Foreign Key referencing `categories.id` (ON DELETE CASCADE)

---

## 🔌 API Endpoints Summary

### General
*   `GET /`: Welcome index pointing to `/docs`.

### Categories (`/categories`)
*   `POST /categories`: Create a new category.
*   `GET /categories`: Retrieve categories list (supported query params: `skip`, `limit`).
*   `GET /categories/{category_id}`: Retrieve a specific category.
*   `DELETE /categories/{category_id}`: Delete a category (cascades deletion to all its products).

### Products (`/products`)
*   `POST /products`: Create a product.
*   `GET /products`: Retrieve products with advanced parameters:
    *   `category_id` (int, optional)
    *   `search` (str, optional)
    *   `min_price` (float, optional)
    *   `max_price` (float, optional)
    *   `sort_by` (str: `id`, `name`, `price`, `stock`; default `id`)
    *   `sort_order` (str: `asc`, `desc`; default `asc`)
    *   `page` (int, default `1`)
    *   `limit` (int, default `10`)
*   `GET /products/{product_id}`: Retrieve detailed product info including Category details.
*   `PUT /products/{product_id}`: Update product fields.
*   `DELETE /products/{product_id}`: Delete a product.

---

## 🛠️ Step-by-Step Setup

1.  **Configure PostgreSQL**
    Ensure your PostgreSQL server is running and matches the connection credentials:
    `postgresql+asyncpg://postgres:mysecretypassword@localhost:5432/postgres`

2.  **Initialize Environment & Install Packages**
    ```bash
    # Create the virtual environment
    python -m venv .venv
    
    # Activate the environment (Windows)
    .venv\Scripts\activate
    
    # Install Python packages
    pip install -r requirements.txt
    ```

3.  **Run the Server**
    ```bash
    python run.py
    ```
    The server will startup on `http://127.0.0.1:8000`. You can visit `http://127.0.0.1:8000/docs` to test endpoints interactively.

"""
Vanna.ai setup with ChromaDB (HNSW indexing) for Text-to-SQL.

Key Architecture:
- DDL statements and schema are stored as vector embeddings
- Training questions are embedded for similarity-based matching
- ChromaDB uses HNSW (Hierarchical Navigable Small World) indexing
  for efficient approximate nearest neighbor search
"""

import os
from vanna.chromadb import ChromaDB_VectorStore
from vanna.openai import OpenAI_Chat
import chromadb


class TextToSQLEngine(ChromaDB_VectorStore, OpenAI_Chat):
    """
    Custom Vanna class combining:
    - ChromaDB for vector storage (uses HNSW indexing internally)
    - OpenAI for LLM-based SQL generation
    """

    def __init__(self, config=None):
        # Initialize ChromaDB with persistent storage
        ChromaDB_VectorStore.__init__(
            self,
            config={
                "path": "./chroma_data",  # Persistent storage
                "collection_metadata": {
                    "hnsw:space": "cosine",  # HNSW distance metric
                    "hnsw:construction_ef": 100,  # Construction accuracy
                    "hnsw:search_ef": 50,  # Search accuracy
                },
            },
        )

        # Initialize OpenAI Chat
        OpenAI_Chat.__init__(
            self,
            config={
                "api_key": os.environ.get("OPENAI_API_KEY"),
                "model": "gpt-4o-mini",  # Cost-effective model
            },
        )


# Training questions that will be embedded for similarity matching
TRAINING_QUESTIONS = [
    {
        "question": "What are the top 5 best selling products?",
        "sql": """
            SELECT p.name, SUM(oi.quantity) as total_sold
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            GROUP BY p.product_id, p.name
            ORDER BY total_sold DESC
            LIMIT 5;
        """,
    },
    {
        "question": "Show me total revenue by category",
        "sql": """
            SELECT p.category, SUM(oi.quantity * oi.unit_price) as revenue
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            GROUP BY p.category
            ORDER BY revenue DESC;
        """,
    },
    {
        "question": "Who are my top customers by order value?",
        "sql": """
            SELECT c.name, c.email, SUM(o.total_amount) as total_spent
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            GROUP BY c.customer_id, c.name, c.email
            ORDER BY total_spent DESC
            LIMIT 10;
        """,
    },
    {
        "question": "How many orders are pending?",
        "sql": """
            SELECT COUNT(*) as pending_orders
            FROM orders
            WHERE status = 'pending';
        """,
    },
    {
        "question": "What is the average order value?",
        "sql": """
            SELECT ROUND(AVG(total_amount), 2) as avg_order_value
            FROM orders;
        """,
    },
    {
        "question": "List all products with low stock (less than 100)",
        "sql": """
            SELECT name, category, stock_quantity
            FROM products
            WHERE stock_quantity < 100
            ORDER BY stock_quantity ASC;
        """,
    },
    {
        "question": "Show orders from the last 7 days",
        "sql": """
            SELECT o.order_id, c.name as customer, o.total_amount, o.status, o.order_date
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            WHERE o.order_date >= date('now', '-7 days')
            ORDER BY o.order_date DESC;
        """,
    },
    {
        "question": "What products have never been ordered?",
        "sql": """
            SELECT p.name, p.category, p.price
            FROM products p
            LEFT JOIN order_items oi ON p.product_id = oi.product_id
            WHERE oi.item_id IS NULL;
        """,
    },
    {
        "question": "Show me the monthly revenue trend",
        "sql": """
            SELECT strftime('%Y-%m', order_date) as month,
                   SUM(total_amount) as revenue,
                   COUNT(*) as order_count
            FROM orders
            GROUP BY strftime('%Y-%m', order_date)
            ORDER BY month;
        """,
    },
    {
        "question": "Which city has the most customers?",
        "sql": """
            SELECT city, COUNT(*) as customer_count
            FROM customers
            GROUP BY city
            ORDER BY customer_count DESC
            LIMIT 5;
        """,
    },
]


def initialize_vanna():
    """Initialize and return the Vanna engine."""
    vn = TextToSQLEngine()
    return vn


def train_vanna(vn, ddl_statements):
    """
    Train Vanna with:
    1. DDL statements (schema embeddings)
    2. Training questions (Q&A pairs for similarity matching)
    """

    print("🔄 Training Vanna with DDL statements...")

    # Train on DDL - each statement is embedded separately
    ddl_parts = [stmt.strip() for stmt in ddl_statements.split(";") if stmt.strip()]
    for ddl in ddl_parts:
        if ddl and "CREATE TABLE" in ddl:
            vn.train(ddl=ddl + ";")
            print(f"  ✓ Embedded: {ddl.split('(')[0].strip()}")

    print("\n🔄 Training with question-SQL pairs...")

    # Train on Q&A pairs - questions are embedded for similarity search
    for qa in TRAINING_QUESTIONS:
        vn.train(question=qa["question"], sql=qa["sql"])
        print(f"  ✓ Added: '{qa['question'][:50]}...'")

    print("\n✅ Training complete!")
    print(f"   - DDL statements embedded for schema understanding")
    print(f"   - {len(TRAINING_QUESTIONS)} training questions embedded for similarity matching")

    return vn


def get_training_info():
    """Return information about training data for display."""
    return {
        "training_questions": TRAINING_QUESTIONS,
        "description": """
This system uses semantic embeddings to improve SQL generation:

**1. Schema Embeddings (DDL)**
- Database schema is stored as vector embeddings
- When you ask a question, relevant schema context is retrieved
- Uses HNSW indexing for fast similarity search

**2. Training Question Embeddings**
- Past Q&A pairs are embedded as vectors
- Your query is compared to similar past questions
- Matching examples guide the SQL generation

**3. HNSW Indexing**
- Hierarchical Navigable Small World graphs
- O(log N) query time complexity
- Balances speed and accuracy for retrieval
        """,
    }



# 🔍 Text-to-SQL Demo with Semantic Embeddings

A lightweight demo showcasing **Text-to-SQL** powered by [Vanna.ai](https://vanna.ai), using vector embeddings for intelligent SQL generation.

![Demo](https://img.shields.io/badge/Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python)

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **Schema Embeddings** | DDL statements stored as vectors, not raw data |
| **HNSW Indexing** | Fast approximate nearest neighbor search |
| **Training Questions** | Q&A pairs embedded for similarity matching |
| **Lightweight** | SQLite + ChromaDB, no heavy infrastructure |

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    User Question                              │
│                 "Show top selling products"                   │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                  Vector Embedding                             │
│              (OpenAI text-embedding)                          │
└──────────────────────┬───────────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │                         │
          ▼                         ▼
┌─────────────────────┐   ┌─────────────────────┐
│   Schema Context    │   │  Similar Questions  │
│   (DDL Embeddings)  │   │  (Q&A Embeddings)   │
│                     │   │                     │
│  HNSW Index Search  │   │  HNSW Index Search  │
└─────────┬───────────┘   └──────────┬──────────┘
          │                          │
          └──────────┬───────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────┐
│                    LLM (GPT-4o-mini)                          │
│        Context: Schema + Similar Examples + Question          │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                   Generated SQL                               │
│   SELECT name, SUM(quantity) FROM products JOIN ...           │
└──────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd text-to-sql-demo

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Locally

```bash
# Optional: Create the database first
python setup_database.py

# Launch the app
streamlit run app.py
```

### 3. Open in Browser

Navigate to `http://localhost:8501`

## 🌐 Deploy to Streamlit Cloud

1. **Push to GitHub** - Upload this repo to your GitHub account

2. **Connect to Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`

3. **Add Secrets**
   - In Streamlit Cloud dashboard → Settings → Secrets
   - Add your OpenAI API key:
   ```toml
   OPENAI_API_KEY = "sk-your-key-here"
   ```

4. **Deploy!** 🎉

## 📁 Project Structure

```
text-to-sql-demo/
├── app.py              # Streamlit frontend
├── vanna_setup.py      # Vanna.ai configuration + training
├── setup_database.py   # SQLite database creation
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 🔧 How It Works

### 1. Schema Embeddings (Not Full Data)

Instead of embedding entire datasets, we only embed the **DDL statements**:

```sql
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price DECIMAL(10, 2)
);
```

This gives the LLM structural understanding without exposing data.

### 2. HNSW Indexing

ChromaDB uses **Hierarchical Navigable Small World** graphs for vector search:

- **O(log N)** query complexity
- Configurable accuracy/speed tradeoff
- Cosine similarity for semantic matching

### 3. Training Questions

Pre-embedded Q&A pairs guide SQL generation:

| Question | SQL Template |
|----------|--------------|
| "Top 5 products by revenue" | `SELECT ... ORDER BY revenue DESC LIMIT 5` |
| "Orders by status" | `SELECT ... GROUP BY status` |

When a user asks a similar question, the most relevant examples are retrieved and included in the prompt.

## 🎯 Example Queries

Try these in the demo:

- "What are the top 5 best selling products?"
- "Show me total revenue by category"
- "How many orders are pending?"
- "Which customers have spent the most?"
- "List products with low stock"

## 📊 Sample Database

The demo uses an e-commerce database with:

| Table | Description |
|-------|-------------|
| `products` | 15 items across categories |
| `customers` | 10 sample customers |
| `orders` | 13 orders with various statuses |
| `order_items` | Line items linking orders to products |

## 🔑 API Keys Required

- **OpenAI API Key** - For embeddings and SQL generation
  - Get one at [platform.openai.com](https://platform.openai.com)

## 🛠️ Customization

### Add Your Own Training Questions

Edit `vanna_setup.py` and add to `TRAINING_QUESTIONS`:

```python
{
    "question": "Your question here",
    "sql": "SELECT ... FROM your_table ...",
}
```

### Use Your Own Database

1. Modify `setup_database.py` with your schema
2. Update DDL statements
3. Restart the app

## 📝 License

MIT License - Feel free to use and modify!

---

<div align="center">
  <p>Built with ❤️ using <a href="https://vanna.ai">Vanna.ai</a> + <a href="https://www.trychroma.com">ChromaDB</a> + <a href="https://streamlit.io">Streamlit</a></p>
</div>



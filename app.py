"""
Text-to-SQL Demo using Vanna.ai
A simple Streamlit app demonstrating semantic SQL generation.
"""

import streamlit as st
import pandas as pd
import sqlite3
import os

from setup_database import setup_database, get_ddl, DATABASE_PATH
from vanna_setup import initialize_vanna, train_vanna, get_training_info

# Page config
st.set_page_config(
    page_title="Text-to-SQL Demo",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Outfit:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        border: 1px solid #e94560;
        box-shadow: 0 4px 20px rgba(233, 69, 96, 0.2);
    }
    
    .main-header h1 {
        color: #fff;
        font-weight: 700;
        margin: 0;
        font-size: 2.5rem;
    }
    
    .main-header p {
        color: #a0a0a0;
        margin-top: 0.5rem;
        font-size: 1.1rem;
    }
    
    .sql-box {
        background: #0d1117;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 1.5rem;
        font-family: 'JetBrains Mono', monospace;
        color: #58a6ff;
        font-size: 0.9rem;
        overflow-x: auto;
    }
    
    .info-card {
        background: linear-gradient(145deg, #1e1e2f 0%, #2d2d44 100%);
        border: 1px solid #3d3d5c;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        color: white;
    }
    
    .stTextInput input {
        border-radius: 12px !important;
        border: 2px solid #30363d !important;
        background: #0d1117 !important;
        color: #c9d1d9 !important;
        font-size: 1.1rem !important;
        padding: 0.75rem 1rem !important;
    }
    
    .stTextInput input:focus {
        border-color: #e94560 !important;
        box-shadow: 0 0 0 3px rgba(233, 69, 96, 0.2) !important;
    }
    
    .stButton button {
        background: linear-gradient(135deg, #e94560 0%, #ff6b6b 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        transition: transform 0.2s, box-shadow 0.2s !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(233, 69, 96, 0.4) !important;
    }
    
    .architecture-box {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    code {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def run_query(sql: str) -> pd.DataFrame:
    """Execute SQL and return results as DataFrame."""
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        df = pd.read_sql_query(sql, conn)
        return df
    except Exception as e:
        st.error(f"SQL Error: {e}")
        return pd.DataFrame()
    finally:
        conn.close()


def init_session_state():
    """Initialize session state variables."""
    if "vanna" not in st.session_state:
        st.session_state.vanna = None
    if "trained" not in st.session_state:
        st.session_state.trained = False
    if "history" not in st.session_state:
        st.session_state.history = []


def setup_vanna():
    """Setup Vanna with training data."""
    with st.spinner("🔄 Initializing Text-to-SQL engine..."):
        # Setup database if needed
        if not os.path.exists(DATABASE_PATH):
            setup_database()

        # Initialize Vanna
        vn = initialize_vanna()

        # Train with DDL and questions
        ddl = get_ddl()
        train_vanna(vn, ddl)

        # Connect to database
        vn.connect_to_sqlite(DATABASE_PATH)

        st.session_state.vanna = vn
        st.session_state.trained = True


def main():
    init_session_state()

    # Header
    st.markdown(
        """
        <div class="main-header">
            <h1>🔍 Text-to-SQL with Semantic Embeddings</h1>
            <p>Ask questions in natural language • Get SQL • See results instantly</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")

        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            placeholder="sk-...",
            help="Your OpenAI API key for SQL generation",
        )

        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key

        st.divider()

        # Initialize button
        if st.button("🚀 Initialize Engine", use_container_width=True):
            if not api_key:
                st.error("Please enter your OpenAI API key first!")
            else:
                setup_vanna()
                st.success("✅ Engine ready!")

        st.divider()

        # Architecture info
        st.markdown("## 🏗️ Architecture")
        st.markdown(
            """
            **How it works:**
            
            1️⃣ **Schema Embeddings**
            DDL statements stored as vectors
            
            2️⃣ **Training Questions**  
            Q&A pairs embedded for similarity
            
            3️⃣ **HNSW Indexing**
            Fast approximate nearest neighbor search
            
            4️⃣ **LLM Generation**
            GPT-4 generates SQL from context
            """
        )

        st.divider()

        # Sample questions
        st.markdown("## 💡 Try These")
        sample_questions = [
            "Show me top 5 products by revenue",
            "How many orders are pending?",
            "What is the average order value?",
            "List customers from New York",
            "Show total sales by category",
        ]

        for q in sample_questions:
            if st.button(q, key=f"sample_{q}", use_container_width=True):
                st.session_state.current_question = q

    # Main content
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### 💬 Ask Your Question")

        # Question input
        default_q = st.session_state.get("current_question", "")
        question = st.text_input(
            "Type your question",
            value=default_q,
            placeholder="e.g., What are the top selling products?",
            label_visibility="collapsed",
        )

        # Generate SQL button
        if st.button("🔮 Generate SQL", use_container_width=True):
            if not st.session_state.trained:
                st.warning("⚠️ Please initialize the engine first (sidebar)")
            elif not question:
                st.warning("Please enter a question")
            else:
                with st.spinner("🧠 Generating SQL..."):
                    try:
                        vn = st.session_state.vanna
                        sql = vn.generate_sql(question)

                        if sql:
                            # Display SQL
                            st.markdown("### 📝 Generated SQL")
                            st.code(sql, language="sql")

                            # Execute and show results
                            st.markdown("### 📊 Results")
                            df = run_query(sql)

                            if not df.empty:
                                st.dataframe(df, use_container_width=True)

                                # Add to history
                                st.session_state.history.append(
                                    {"question": question, "sql": sql, "rows": len(df)}
                                )
                            else:
                                st.info("Query returned no results")
                        else:
                            st.error("Could not generate SQL for this question")

                    except Exception as e:
                        st.error(f"Error: {str(e)}")

    with col2:
        st.markdown("### 📈 Query History")

        if st.session_state.history:
            for i, h in enumerate(reversed(st.session_state.history[-5:])):
                with st.expander(f"Q: {h['question'][:40]}...", expanded=False):
                    st.code(h["sql"], language="sql")
                    st.caption(f"Returned {h['rows']} rows")
        else:
            st.info("Your query history will appear here")

    # Footer with explanation
    st.divider()

    with st.expander("📚 How This Works - Technical Details", expanded=False):
        info = get_training_info()
        st.markdown(info["description"])

        st.markdown("### Training Questions (Embedded for Similarity)")
        for q in info["training_questions"][:5]:
            st.markdown(f"- *\"{q['question']}\"*")

    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; padding: 1rem;">
            Built with <span style="color: #e94560">♥</span> using 
            <strong>Vanna.ai</strong> + <strong>ChromaDB</strong> + <strong>Streamlit</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()



import streamlit as st
import sqlite3
import requests
import pandas as pd

# ----------------------------
# Database Setup
# ----------------------------
conn = sqlite3.connect("quotes.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS quote_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote TEXT,
    author TEXT
)
""")
conn.commit()

# ----------------------------
# Functions
# ----------------------------
def fetch_quote():
    url = "https://api.quotable.io/random"

    try:
        response = requests.get(url)
        data = response.json()

        quote = data["content"]
        author = data["author"]

        return quote, author

    except Exception as e:
        st.error(f"Error fetching quote: {e}")
        return None, None


def save_quote(quote, author):
    cursor.execute(
        "INSERT INTO quote_history (quote, author) VALUES (?, ?)",
        (quote, author)
    )
    conn.commit()


def get_history():
    cursor.execute("""
    SELECT * FROM quote_history
    ORDER BY id DESC
    """)
    return cursor.fetchall()

# ----------------------------
# Streamlit UI
# ----------------------------
st.title("📜 Random Quote Generator")

st.write("Click the button below to fetch a random quote.")

if st.button("Get Random Quote"):

    quote, author = fetch_quote()

    if quote:
        save_quote(quote, author)

        st.success("Quote Fetched Successfully!")

        st.markdown("### Quote")
        st.info(f'"{quote}"')

        st.markdown(f"**Author:** {author}")

st.markdown("---")

st.subheader("📚 Quote History")

history = get_history()

if history:

    df = pd.DataFrame(
        history,
        columns=["ID", "Quote", "Author"]
    )

    st.dataframe(
        df[["Quote", "Author"]],
        use_container_width=True
    )

else:
    st.warning("No quotes fetched yet.")
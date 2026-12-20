# Shopping Assistant

A Streamlit shopping chat that searches a seeded SQLite catalog and can place
prototype orders by inserting a row into the `orders` table. Product search
filters include product type, organic status, maximum price, and minimum
average review rating.

## Run locally

1. Copy `.env` to `.env` and set `GROQ_API_KEY` to a GroqCloud API key.
2. Install dependencies and start Streamlit:

   ```powershell
   uv sync
   uv run streamlit run main.py
   ```

The database is created and seeded on first run. Set `DB_PATH` to use a
different SQLite file. Orders are stored locally; payment and fulfillment are
not part of this prototype.

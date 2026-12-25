# Paisa Saathi
A voice-first money assistant in Indian languages, for the Sarvam year-end hackathon (Save More Money track).

- Log spending by voice or text (Saaras, Sarvam-105B, Bulbul)
- Explain a bill from a photo or PDF (Sarvam Vision)
- "Should I buy this?" advice from your own numbers
- Spot repeat payments

## Run
    python -m venv .venv
    .venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env         # Linux/Mac: cp
    python app.py


Single-user local demo: there is no login. Do not commit real bills or your `.env`.

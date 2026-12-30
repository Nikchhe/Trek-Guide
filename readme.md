# 🏔️ Nepal Trek Guide

## Treks covered

- Langtang Valley
- Everest Base Camp
- Annapurna Base Camp
- Annapurna Circuit
- Ghorepani Poon Hill
- Manaslu Circuit

## How it works 
1. ingest.py splits the Markdown guides in data/ into chunks (chunks.json).
2. embed.py creates Gemini embeddings (embeddings.json).
3. search.py finds the 3 chunks closest to the question.
4. answer.py sends them to Gemini to write the answer.
5. app.py provides the Streamlit web page.


## Tech stack
Python, Streamlit and the Gemini API.

## Disclaimer

The trek notes are unverified starter content, and AI answers can be wrong. Confirm routes, permits, costs and safety information with official sources or a registered trekking agency before you go.
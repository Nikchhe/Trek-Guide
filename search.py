import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

with open("embeddings.json", encoding="utf-8") as f:
    chunks = json.load(f)

def embed_question(question):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=len(chunks[0]["embedding"]),
        ),
    )
    return result.embeddings[0].values

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)

def search(question, top_k=3):
    q = embed_question(question)
    scored = [(similarity(q, c["embedding"]), c) for c in chunks]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:top_k]

if __name__ == "__main__":
    question = input("Ask about a trek: ")
    for score, c in search(question):
        print(f"\n[{score:.3f}] {c['source']} - {c['section']}")
        print(c["text"][:300])
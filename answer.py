import time
from google.genai import errors
from search import search, client

MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash"]

def generate(prompt):
    for model in MODELS:
        for attempt in range(3):
            try:
                return client.models.generate_content(
                    model=model, contents=prompt
                ).text
            except errors.ServerError:
                print(f"{model} is busy, retrying...", flush=True)
                time.sleep(2 ** attempt)
    return "The AI service is busy. Please try again in a few minutes."

def answer(question):
    results = search(question, top_k=3)
    context = "\n\n".join(c["text"] for _, c in results)

    prompt = f"""You are a trekking guide assistant for Nepal.
Answer using only the context below.
If the answer is not there, say "I don't have that information."
Do not mention sources, file names or section names.

Context:
{context}

Question: {question}"""

    return generate(prompt)

if __name__ == "__main__":
    print(answer(input("Ask about a trek: ")))
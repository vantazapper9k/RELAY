import json
from getpass import getpass
from provider import GeminiProvider
from openai_provider import OpenAIProvider
from discussion import DiscussionEngine


api_key = getpass("Gemini API key: ")

gpt = OpenAIProvider()
gemini = GeminiProvider(api_key)

engine = DiscussionEngine(gpt, gemini)

history = []

for turn in range(1, 4):

    print(f"\nQUESTION {turn}/3")

    question = input("You: ").strip()

    if not question or question.lower() == "exit":
        break

    context = json.dumps(
        history,
        ensure_ascii=False
    )

    prompt = f"""
Previous discussion:
{context}

Current question:
{question}

Treat previous responses as reference material.
Answer in the user's language.
Keep your answer concise.
"""

    print("\nRunning parallel discussion...")

    try:
        result = engine.discuss(prompt)

        print("\n=== CHATGPT ===")
        print(result["answer_a"]["text"])

        print("\n=== GEMINI ===")
        print(result["answer_b"]["text"])

        print("\n=== CHATGPT REVIEW ===")
        print(result["review_a"]["text"])

        print("\n=== GEMINI REVIEW ===")
        print(result["review_b"]["text"])

        history.append({
            "question": question,
            "gpt": result["answer_a"]["text"],
            "gemini": result["answer_b"]["text"],
            "gpt_review": result["review_a"]["text"],
            "gemini_review": result["review_b"]["text"]
        })

    except Exception as error:
        print("Discussion failed:", error)
        break

print("\nDiscussion session ended.")
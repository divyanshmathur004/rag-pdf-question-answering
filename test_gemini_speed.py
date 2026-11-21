
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)

max_attempts = 3

for attempt in range(max_attempts):

    try:
        start = time.perf_counter()

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",gemini-3.8-flash
            contents="What does GPT stand for? Answer in one sentence."
        )

        elapsed = time.perf_counter() - start

        print("\nGemini response:")
        print(response.text)
        print(f"\nResponse time: {elapsed:.2f} seconds")

        break

    except Exception as e:

        print(f"\nAttempt {attempt + 1} failed: {e}")

        if attempt == max_attempts - 1:
            print("Gemini is currently unavailable.")
        else:
            wait = 2 ** (attempt + 1)
            print(f"Retrying in {wait} seconds...")
            time.sleep(wait)

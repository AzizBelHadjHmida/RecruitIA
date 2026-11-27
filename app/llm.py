import os

from dotenv import load_dotenv
from litellm import completion

load_dotenv()


MODEL_ID = os.getenv("MODEL_ID")

def ask_llm(prompt: str) -> str:
    """
    Send a prompt directly to the LLM and return its text response.
    """

    response = completion(
        model=MODEL_ID,
        api_key=os.getenv("MODEL_API_KEY"),
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response.choices[0].message.content
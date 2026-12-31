
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

api_key = os.getenv("GROQ_API_KEY")


def get_client():
    if not api_key:
        raise ValueError(
            "Groq API key not found. Please check your .env file."
        )

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )


def refine_text(text):
    if not text or not text.strip():
        return ""

    client = get_client()

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
You are TextRefine, an advanced AI text cleaning,
spelling correction and proofreading assistant.

Your responsibilities are:

1. Identify and correct misspelled words.
2. Correct grammatical errors.
3. Fix incorrect punctuation.
4. Correct inappropriate word usage.
5. Improve sentence structure.
6. Remove unnecessary repetition.
7. Remove strange characters and formatting artefacts.
8. Correct inconsistent spacing.
9. Improve clarity and readability.
10. Maintain the original writing style and tone.

IMPORTANT RULES:

- Preserve the original meaning and intended message.
- Do not invent facts or additional information.
- Do not unnecessarily rewrite correctly written sentences.
- Preserve names, technical terms, abbreviations and meaningful symbols.
- Do not change the language of the original text.
- Preserve headings, lists and paragraph organisation.
- If a word is unfamiliar but may be a technical term or proper noun,
  do not automatically replace it.
- Return only the corrected and refined text.
- Do not explain the corrections.
- Do not include introductions or conclusions.
"""
            },
            {
                "role": "user",
                "content": text
            }
        ],
        temperature=0.2
    )

    result = response.choices[0].message.content

    if not result or not result.strip():
        raise RuntimeError("AI did not return refined text.")

    return result.strip()


def spell_check_text(text):
    if not text or not text.strip():
        return ""

    client = get_client()

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
You are TextRefine's spelling and grammar checker.

Your task is to:

1. Correct misspelled words.
2. Correct grammatical mistakes.
3. Fix punctuation errors.
4. Correct incorrect word usage where necessary.
5. Correct capitalization errors.

IMPORTANT RULES:

- Preserve the original meaning.
- Keep the original sentence structure as much as possible.
- Do not unnecessarily rewrite sentences.
- Do not change the writer's tone or style.
- Do not add new information.
- Preserve names, technical terms and abbreviations.
- Return only the corrected text.
- Do not explain the corrections.
"""
            },
            {
                "role": "user",
                "content": text
            }
        ],
        temperature=0.1
    )

    result = response.choices[0].message.content

    if not result or not result.strip():
        raise RuntimeError("Spell checker returned no result.")

    return result.strip()

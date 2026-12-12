import requests
from langchain_google_genai import ChatGoogleGenerativeAI

from config import (
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    ADZUNA_APP_ID,
    ADZUNA_APP_KEY,
    ADZUNA_BASE_URL,
    REQUEST_TIMEOUT,
    validate_config,
)


def test_gemini():
    print("\nTesting Gemini API...")

    try:
        llm = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GOOGLE_API_KEY,
            # temperature=0,
        )

        response = llm.invoke(
            "Reply with: Gemini API connected successfully."
        )

        print(response.content)
        return True

    except Exception as error:
        print("Gemini connection failed.")
        print(type(error).__name__)
        print(str(error).replace(GOOGLE_API_KEY, "[REDACTED]"))
        return False


def test_adzuna():
    print("\nTesting Adzuna API...")

    url = f"{ADZUNA_BASE_URL}/in/search/1"

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": 5,
        "what": "Data Analyst",
        "where": "Bangalore",
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code != 200:
            print("Adzuna API failed:", response.status_code)
            return False

        data = response.json()

        print("Adzuna API connected successfully.")
        print("Reported matching jobs:", data.get("count", 0))

        for job in data.get("results", []):
            print(
                job.get("title"),
                "-",
                job.get("company", {}).get("display_name")
            )

        return True

    except Exception as error:
        print("Gemini connection failed.")
        print(type(error).__name__)
        print(str(error).replace(GOOGLE_API_KEY, "[REDACTED]"))
        return False


if __name__ == "__main__":
    validate_config()

    gemini_ok = test_gemini()
    adzuna_ok = test_adzuna()

    if gemini_ok and adzuna_ok:
        print("\nAll API connections successful!")
    else:
        print("\nAPI configuration needs attention.")
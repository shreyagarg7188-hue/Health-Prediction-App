
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


def generate_health_remarks(glucose, haemoglobin, cholesterol):

    if not API_KEY:
        return "AI service unavailable: API key not configured."

    try:
        client = genai.Client(api_key=API_KEY)

        prompt = f"""
        You are an educational health information assistant.

        Review these patient blood test values:

        Glucose: {glucose}
        Haemoglobin: {haemoglobin}
        Cholesterol: {cholesterol}

        Provide a short, structured interpretation.

        Explain each parameter separately:
        1. Glucose
        2. Haemoglobin
        3. Cholesterol

        For each parameter:
        - Mention whether the value may need attention.
        - Explain possible health indicators cautiously.
        - Do not diagnose any disease.

        Important:
        - Units and fasting status have not been provided.
        - Reference ranges may vary between laboratories.
        - Do not assume units or fasting status.
        - Clearly mention these limitations.
        - Recommend consulting a qualified healthcare professional.

        Keep the response within 100 words.
        Use simple and understandable English.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text

    except Exception as error:
        print("Gemini API Error:", error)
        return "AI remarks could not be generated. Please try again."

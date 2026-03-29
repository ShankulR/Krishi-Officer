import os
import google.genai as genai
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

# Lazy initialization — we configure the model only on first call.
# This prevents a crash at import time when GEMINI_API_KEY is missing
# (which always happens during Vercel's build phase).
_client = None


def _get_model():
    """Create and cache the Gemini model on first use."""
    global _client
    if _client is None:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Add it to Vercel Environment Variables or your local .env file."
            )
        _client = genai.Client(api_key=api_key)
    return _client


def get_gemini_analysis(image_file=None, prompt=None):
    """
    Centralized function to get AI analysis.
    Supports Image + Text, Text only, or Image only (with default prompt).
    """
    if not image_file and not prompt:
        raise ValueError("Either an image or a prompt must be provided.")

    contents = []

    if prompt:
        contents.append(prompt)

    if image_file:
        try:
            img = Image.open(image_file)
            contents.append(img)
        except Exception as e:
            raise ValueError(f"Failed to process image: {str(e)}")

    try:
        client = _get_model()
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=contents
        )
        if not response or not response.text:
            raise Exception("Empty response from Gemini API. The model may have blocked the content.")
        return response.text
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Gemini Generation Error: {str(e)}\n{error_trace}")
        raise Exception(f"AI Generation Error: {str(e)}")
import requests
import logging
import time

logger = logging.getLogger(__name__)

OLLAMA_URL  = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3"   # Change to "llama3", "mistral", etc. as needed
TIMEOUT     = 120       # seconds
MAX_RETRIES = 2


def _call_ollama(prompt: str, model: str = OLLAMA_MODEL) -> str:
    """
    Internal function to call the Ollama API with retry logic.
    Returns the response text or an error message.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 800
        }
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"Ollama call attempt {attempt}/{MAX_RETRIES} (model: {model})")
            response = requests.post(OLLAMA_URL, json=payload, timeout=TIMEOUT)
            response.raise_for_status()
            result = response.json().get("response", "").strip()
            if result:
                return result
            logger.warning("Empty response from Ollama.")
            return "The AI returned an empty response. Try again."

        except requests.exceptions.ConnectionError:
            logger.error("Ollama is not running.")
            return (
                "⚠️ Ollama is not running.\n"
                "Start it with: `ollama run phi3`"
            )

        except requests.exceptions.Timeout:
            logger.warning(f"Ollama timeout on attempt {attempt}.")
            if attempt < MAX_RETRIES:
                time.sleep(2)
                continue
            return "⚠️ AI response timed out. Your resume may be too large — try a shorter version."

        except requests.exceptions.HTTPError as e:
            logger.error(f"Ollama HTTP error: {e}")
            return f"⚠️ Ollama error: {e}"

        except Exception as e:
            logger.error(f"Unexpected error calling Ollama: {e}")
            return f"⚠️ Unexpected error: {e}"

    return "⚠️ AI unavailable after retries."


def analyze_resume(text: str) -> str:
    """
    Send resume text to the AI model for structured career feedback.
    """
    # Trim text to avoid token overflow
    truncated = text[:4000] if len(text) > 4000 else text

    prompt = f"""You are a professional career coach and resume expert.

Analyze the following resume and provide structured, actionable feedback in these sections:

## 1. Strengths
List 3-5 strong points about this resume.

## 2. Weaknesses
List 2-4 areas that need improvement.

## 3. Missing Skills
List important skills not present that would strengthen this profile.

## 4. Recommendations
Give 3-5 specific, actionable suggestions to improve this resume.

## 5. Overall Summary
One paragraph summary of the candidate's profile and best-fit roles.

Keep feedback professional, specific, and encouraging.

---
Resume:
{truncated}
"""
    return _call_ollama(prompt)


def chatbot_response(message: str) -> str:
    """
    Respond to a user's career/resume question via the AI model.
    """
    prompt = f"""You are ResumeAI, a friendly and knowledgeable career assistant.
You help people with resume writing, job searching, skill development, and career advice.
Give concise, practical, and encouraging answers.

User: {message}
Assistant:"""
    return _call_ollama(prompt)
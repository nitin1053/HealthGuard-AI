import os
from typing import Optional
import textwrap

# Try OpenAI first (if API key set), otherwise use HF local model via transformers pipeline
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", None)
USE_OPENAI = OPENAI_API_KEY is not None

if USE_OPENAI:
    from openai import OpenAI
    _openai_client = OpenAI(api_key=OPENAI_API_KEY)
else:
    # transformers fallback
    _text_gen = None
    _tokenizer = None
    _model = None
    try:
        from transformers import pipeline
        # For now, we'll use a simple rule-based fallback instead of loading a model
        # Uncomment and install transformers if you want to use local models
        # HF_MODEL = os.environ.get("HF_FALLBACK_MODEL", "mistralai/Mistral-7B-Instruct")
        # _tokenizer = AutoTokenizer.from_pretrained(HF_MODEL)
        # _model = AutoModelForCausalLM.from_pretrained(HF_MODEL, device_map="auto")
        # _text_gen = pipeline("text-generation", model=_model, tokenizer=_tokenizer, do_sample=False)
    except Exception as e:
        pass

PROMPT_TEMPLATE = """
You are a helpful, empathetic medical assistant (non-diagnostic).
User context: {risk_summary}
User message: {user_text}

Provide a concise, friendly reply (2-6 short paragraphs) with:
- High-level summary of the risk
- Practical next steps (monitoring, when to see a doctor)
- Low-effort lifestyle suggestions (diet, exercise)
- A clear disclaimer: not a medical professional

Keep it short and usable.
"""

def generate_advice(user_text: str, risk_summary: str, payload: dict) -> str:
    prompt = PROMPT_TEMPLATE.format(risk_summary=risk_summary, user_text=(user_text or "No further details"))
    if USE_OPENAI:
        # call OpenAI chat/completions
        try:
            resp = _openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
            )
            out = resp.choices[0].message.content
            return out
        except Exception as e:
            return f"(LLM error: {e}) Here's basic advice: maintain healthy diet, get medical checkup."

    # fallback to transformers-based pipeline
    if _text_gen is not None:
        try:
            generations = _text_gen(prompt, max_new_tokens=256, do_sample=False)
            txt = generations[0]['generated_text']
            # trim prompt echo if present
            if prompt.strip() in txt:
                txt = txt.replace(prompt, "")
            return txt.strip()
        except Exception as e:
            return f"(Local LLM error: {e}) Basic advice: maintain healthy diet, get medical checkup."

    # final fallback (no LLM available)
    return "We couldn't access an LLM at the moment. Basic suggestions: monitor vitals, consult a physician if concerned, maintain a balanced diet and regular exercise."

import json
import re
from openai import OpenAI

def _extract_json(text):
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    # fallback: extract first JSON object
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in model output.")
    return json.loads(m.group(0))

def generate_cad_json(system_prompt, user_prompt):
    try:
        client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
        models = client.models.list()
        if not models.data:
            return None, "No model loaded in LM Studio."

        model_id = models.data[0].id
        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.05,
            max_tokens=6000
        )
        content = response.choices[0].message.content or ""
        return _extract_json(content), None
    except Exception as e:
        return None, str(e)

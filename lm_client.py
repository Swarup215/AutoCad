import json
from openai import OpenAI

def generate_cad_json(system_prompt, user_prompt):
    try:
        client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
        models = client.models.list()
        if not models.data:
            return None, "No models loaded in LM Studio."
        
        model_id = models.data[0].id

        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1
        )
        content = response.choices[0].message.content.strip()
        
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        content = content.strip()
        return json.loads(content), None
    except Exception as e:
        return None, str(e)

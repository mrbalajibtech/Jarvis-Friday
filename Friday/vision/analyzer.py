import base64,requests
from pathlib import Path
from config.settings import OPENROUTER_API_KEY,OPENROUTER_VISION_MODEL,OPENROUTER_URL
def analyze(path: Path, question: str):
    if not path or not path.exists(): return 'I could not capture an image.'
    if not OPENROUTER_API_KEY: return 'Vision requires an OpenRouter API key in .env.'
    encoded=base64.b64encode(path.read_bytes()).decode()
    payload={'model':OPENROUTER_VISION_MODEL,'messages':[{'role':'user','content':[{'type':'text','text':question or 'Describe this image concisely.'},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+encoded}}]}],'max_tokens':400}
    try:
        r=requests.post(OPENROUTER_URL,headers={'Authorization':f'Bearer {OPENROUTER_API_KEY}','Content-Type':'application/json'},json=payload,timeout=45); r.raise_for_status()
        choices=r.json().get('choices') or []; return str(((choices[0].get('message') or {}).get('content') if choices else '') or 'Vision returned no description.').strip()
    except requests.RequestException:return 'Vision analysis is temporarily unavailable.'

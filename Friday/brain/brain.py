from __future__ import annotations
import json,re,time,requests
from config.settings import OPENROUTER_API_KEY,OPENROUTER_MODEL,OPENROUTER_URL
from brain.fallback import parse
PROMPT='''Return JSON only with actions (array), reply (short string), confidence (0-1). You are FRIDAY, a safe Windows assistant planner. Allowed actions: none, coding_help, open_app, open_site, google_search, youtube_search, screenshot, screen_vision, camera_vision, time, system_info, type, remember, recall, remind, shutdown_friday, shutdown_windows. Never produce shell commands; planning only.'''
def json_plan(value):
    text=str(value or '').strip(); text=re.sub(r'^```(?:json)?\s*|\s*```$','',text,flags=re.I|re.S)
    try: data=json.loads(text[text.find('{'):text.rfind('}')+1])
    except Exception: return None
    if not isinstance(data,dict) or not isinstance(data.get('actions'),list): return None
    return data
class Brain:
    def plan(self,text):
        local=parse(text)
        if local is not None: return {'actions':local,'reply':'','confidence':1.0,'source':'local'}
        if not OPENROUTER_API_KEY: return {'actions':[{'action':'none'}],'reply':'I can help with that once an AI API key is configured.','confidence':0,'source':'fallback'}
        payload={'model':OPENROUTER_MODEL,'messages':[{'role':'system','content':PROMPT},{'role':'user','content':str(text)}],'temperature':.1,'max_tokens':600}
        for attempt in range(2):
            try:
                response=requests.post(OPENROUTER_URL,headers={'Authorization':f'Bearer {OPENROUTER_API_KEY}','Content-Type':'application/json'},json=payload,timeout=20)
                if response.status_code==429:
                    if attempt==0: time.sleep(.5); continue
                    break
                if not response.ok: break
                choices=response.json().get('choices') or []; content=((choices[0].get('message') or {}).get('content') if choices else '') or ''
                result=json_plan(content)
                if result: result['source']='openrouter'; return result
            except requests.RequestException: pass
        return {'actions':[{'action':'none'}],'reply':'The AI planner is unavailable. Please try again.','confidence':0,'source':'fallback'}

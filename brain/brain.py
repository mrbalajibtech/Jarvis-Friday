"""OpenRouter JSON action planner with bounded failure handling."""
from __future__ import annotations
import json, re, time
from typing import Any
import requests
from config.settings import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_URL, OPENROUTER_SITE_NAME, OPENROUTER_SITE_URL, OPENROUTER_TIMEOUT
from core.logger import logger
from brain.schemas import action, plan

SYSTEM_PROMPT = '''You are the J.A.R.V.I.S action planner. Return JSON only: {"actions":[{"action":"ACTION","target":null,"query":null,"text":null,"keys":[],"x":null,"y":null,"destination":null,"amount":null,"minutes":null}],"reply":"short response","confidence":0.0}. You only plan; never claim execution. Supported actions: none,greeting,open_app,close_app,open_website,google_search,youtube_search,browser_back,browser_forward,browser_refresh,browser_new_tab,browser_close_tab,type_text,press_key,hotkey,mouse_move,mouse_click,mouse_double_click,mouse_right_click,scroll,screenshot,vision,system_info,get_time,get_date,file_list,file_read,file_create,file_write,file_append,file_copy,file_move,file_delete,open_gmail,open_whatsapp,send_gmail,send_whatsapp,coding_help,remember,recall,forget,set_reminder,list_reminders,cancel_reminder,shutdown_jarvis,shutdown_windows,restart_windows. Use arrays for multiple actions. JSON only.'''

def clean_json(content: Any) -> dict | None:
    if isinstance(content, dict): return content
    value = str(content or "").strip()
    if value.startswith("```"):
        value=re.sub(r"^```(?:json)?\s*|\s*```$", "", value, flags=re.I|re.S).strip()
    for candidate in (value, value[value.find("{"):value.rfind("}")+1] if "{" in value and "}" in value else ""):
        try:
            parsed=json.loads(candidate)
            if isinstance(parsed, dict): return parsed
        except (ValueError, TypeError): pass
    return None

class Brain:
    def __init__(self):
        self.api_key, self.model, self.url = OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_URL
        self.session=requests.Session()
    def _ask_ai(self, user_text: str) -> dict | None:
        if not self.api_key: return None
        payload={"model":self.model,"messages":[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":user_text}],"temperature":0.1,"max_tokens":700}
        headers={"Authorization":f"Bearer {self.api_key}","Content-Type":"application/json","HTTP-Referer":OPENROUTER_SITE_URL,"X-Title":OPENROUTER_SITE_NAME}
        for attempt in range(2):
            try:
                response=self.session.post(self.url, headers=headers, json=payload, timeout=OPENROUTER_TIMEOUT)
                if response.status_code == 429:
                    logger.warning("OPENROUTER RATE LIMIT -> LOCAL FALLBACK")
                    if attempt == 0: time.sleep(0.35); continue
                    return None
                if not response.ok:
                    logger.warning("OpenRouter returned HTTP %s", response.status_code); return None
                choices=(response.json().get("choices") or [])
                message=(choices[0].get("message") or {}) if choices else {}
                return clean_json(message.get("content") or "")
            except requests.RequestException:
                logger.warning("OpenRouter request failed.", exc_info=False)
                if attempt == 0: time.sleep(0.2)
        return None
    def plan(self, user_text: str) -> dict:
        result=self._ask_ai(str(user_text or ""))
        if not result: return plan([action("none")], "AI planning is unavailable and I could not match that locally.", 0.0, "fallback")
        actions=result.get("actions") if isinstance(result.get("actions"), list) else []
        return plan(actions, result.get("reply") or "", result.get("confidence", 0.5), "openrouter")

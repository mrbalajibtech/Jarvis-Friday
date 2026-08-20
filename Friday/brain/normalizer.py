import re
from config.settings import WAKE_WORDS
def normalize(text: str) -> str:
    value=str(text or '').strip()
    for word in sorted(WAKE_WORDS,key=len,reverse=True): value=re.sub(rf'^\s*{re.escape(word)}[,:!\s-]*','',value,flags=re.I)
    value=value.lower()
    for old,new in {'open pannunga':'open','open pannu':'open','search pannu':'search','type pannu':'type','screen shot':'screenshot','sollu':'tell me','konjam':''}.items(): value=re.sub(rf'\b{re.escape(old)}\b',new,value)
    return re.sub(r'\s+',' ',value).strip()

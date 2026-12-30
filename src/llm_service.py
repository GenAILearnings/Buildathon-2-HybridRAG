import os
from .prompts import SYSTEM
def answer(query,evidence,language='தமிழ்',max_chars=11000):
 evidence=evidence[:8]
 context='\n\n'.join(f"[{i+1}] {e['scheme_name']} | {e['text']} | {e['source_url']} | retrieved {e.get('retrieved_date','unknown')} | status {e.get('status','unverified')}" for i,e in enumerate(evidence))[:max_chars]
 if not os.getenv('OPENAI_API_KEY'):
  prefix='செயல்விளக்க முறை: சரிபார்க்கப்பட்ட தற்போதைய திட்ட விவரங்கள் அல்ல.' if language=='தமிழ்' else 'DEMO MODE: Retrieved evidence, not verified current scheme availability.'
  return prefix+'\n\n'+(context or ('ஆதாரம் கிடைக்கவில்லை.' if language=='தமிழ்' else 'No evidence found.'))
 from openai import OpenAI
 try:
  result=OpenAI(api_key=os.getenv('OPENAI_API_KEY'),timeout=25,max_retries=1).chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4o-mini'),temperature=0,max_tokens=650,messages=[{'role':'system','content':SYSTEM},{'role':'user','content':f'Language: {language}\nQuestion: {query[:600]}\nEvidence:\n{context}'}])
  return result.choices[0].message.content or 'No supported answer.'
 except Exception:return 'LLM unavailable. Please consult the cited source evidence.'

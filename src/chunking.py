import re,hashlib,json
from .config import DATA
def chunks_from_records(records,max_words=180,overlap=25):
 if max_words<=overlap or overlap<0:raise ValueError('Invalid chunk settings')
 chunks=[];seen=set()
 for rec in records:
  words=re.findall(r'\S+',rec['scheme_name']+' '+rec['description'])
  step=max_words-overlap
  for start in range(0,len(words),step):
   segment=' '.join(words[start:start+max_words])
   if not segment or segment in seen:continue
   seen.add(segment)
   cid=hashlib.sha256((rec['id']+'|'+str(start)+'|'+segment).encode()).hexdigest()[:20]
   chunks.append({'id':cid,'scheme_id':rec['id'],'scheme_name':rec['scheme_name'],'text':segment,'source_url':rec['source_url'],'retrieved_date':rec['retrieved_date'],'published_date':rec.get('published_date'),'scheme_type':rec['scheme_type'],'status':rec['status'],'section':rec['section']})
 return chunks
def save(chunks):
 path=DATA/'processed'/'chunks.json';path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(chunks,ensure_ascii=False,indent=2),encoding='utf-8')

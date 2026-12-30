"""Conservative TNAU scraper: stops before Kerala, no cross-state leakage."""
import re, json, hashlib, time
from datetime import date
from pathlib import Path
import requests
from bs4 import BeautifulSoup, NavigableString, Tag
from .config import DATA
URL='https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html'
HEADERS={'User-Agent':'TNAUAgriLearningBot/1.0 (educational; respectful rate limits)'}
def clean(s): return re.sub(r'\s+',' ',s or '').strip()
def extract(html, url=URL, retrieved=None):
 soup=BeautifulSoup(html,'html.parser')
 for t in soup(['script','style','nav','footer']):t.decompose()
 root=soup.body or soup
 records=[]; section='Tamil Nadu'; scheme=''; parts=[]; classification='State'; seen=set()
 def flush():
  nonlocal parts
  text=clean(' '.join(parts));parts=[]
  if not scheme or len(text)<35:return
  key=hashlib.sha256((scheme+'|'+text).encode()).hexdigest()[:16]
  if key in seen:return
  seen.add(key)
  records.append({'id':key,'scheme_name':scheme,'scheme_type':classification,'applicable_state':'Tamil Nadu','crop':'Paddy','description':text,'benefits':None,'eligibility':None,'farmer_categories':[],'districts':[],'required_documents':[],'application_procedure':None,'contact_officer':None,'department':None,'source_url':url,'section':section,'retrieved_date':retrieved or date.today().isoformat(),'published_date':None,'status':'Historical or current status unverified'})
 # Iterate semantic blocks, preserving table content, while avoiding double counting descendants.
 for node in root.find_all(['h1','h2','h3','h4','h5','h6','p','table','li'],recursive=True):
  if node.find_parent(['table','li']) and node.name not in ('table','li'):continue
  if node.name=='li' and node.find_parent('table'):continue
  text=clean(node.get_text(' ',strip=True))
  if not text:continue
  if re.search(r'\bKerala\b',text,re.I) and (node.name.startswith('h') or text.lower()=='kerala' or text.lower().startswith('kerala ')):
   flush();break
  if node.name.startswith('h'):
   if re.search(r'central\s+(level\s+)?schemes',text,re.I):flush();classification='Central';section=text;continue
   if re.search(r'state\s+(level\s+)?schemes|tamil nadu',text,re.I):flush();classification='State';section=text;continue
   if text.lower() in ('schemes','top'):continue
   flush();scheme=text[:180]
  elif node.name=='table':
   # Table headers may hold scheme names. Keep complete table as a record.
   rows=[clean(tr.get_text(' | ',strip=True)) for tr in node.find_all('tr')]
   rows=[r for r in rows if r]
   if rows:
    if not scheme:scheme=rows[0][:180]
    parts.extend(rows)
    flush()
  elif text.lower() not in ('top','state level schemes','central schemes'):
   if not scheme and len(text)<160:scheme=text
   else:parts.append(text)
 flush()
 return records

def fetch(url=URL):
 r=requests.get(url,headers=HEADERS,timeout=25);r.raise_for_status();time.sleep(1)
 return r.text

def prepare(html=None):
 DATA.joinpath('raw').mkdir(parents=True,exist_ok=True)
 out=DATA/'processed';out.mkdir(parents=True,exist_ok=True)
 if html is None:html=fetch()
 (DATA/'raw'/'tnau_schemes.html').write_text(html,encoding='utf-8')
 records=extract(html)
 (out/'schemes.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 md='\n\n'.join(f"## {r['scheme_name']}\n\n{r['description']}\n\nSource: {r['source_url']}\nRetrieved: {r['retrieved_date']}" for r in records)
 (out/'tn_agri_schemes.md').write_text(md,encoding='utf-8')
 return records
if __name__=='__main__':print('Use: python -m src.scraper')

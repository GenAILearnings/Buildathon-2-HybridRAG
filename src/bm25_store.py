import re
from rank_bm25 import BM25Okapi
def tokenize(s):return re.findall(r'[\w\u0B80-\u0BFF]+',s.casefold(),re.UNICODE)
class BM25Store:
 def __init__(self,chunks):
  self.chunks=chunks
  self.index=BM25Okapi([tokenize(c['text']) or ['__empty__'] for c in chunks]) if chunks else None
 def search(self,query,k=5):
  if not self.index:return []
  scores=self.index.get_scores(tokenize(query))
  # BM25 can give zero/negative IDF on very small corpora.
  # Exact-term fallback preserves useful matches in demo datasets.
  tokens=set(tokenize(query))
  scores=[max(float(score),float(len(tokens.intersection(tokenize(c['text']))))*0.001) for score,c in zip(scores,self.chunks)]
  return [dict(self.chunks[i],score=float(scores[i])) for i in sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)[:k] if scores[i]>0]

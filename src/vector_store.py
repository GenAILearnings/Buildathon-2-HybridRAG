import json
import numpy as np
from .config import DATA,MODEL
class VectorStore:
 def __init__(self,chunks,model=None):
  self.chunks=chunks;self.model=model;self.index=None
 def embedder(self):
  if self.model is None:
   from sentence_transformers import SentenceTransformer
   self.model=SentenceTransformer(MODEL)
  return self.model
 def build(self):
  import faiss
  if not self.chunks:return
  v=np.asarray(self.embedder().encode([c['text'] for c in self.chunks],normalize_embeddings=True),dtype='float32')
  self.index=faiss.IndexFlatIP(v.shape[1]);self.index.add(v)
 def save(self):
  import faiss
  path=DATA/'indexes';path.mkdir(parents=True,exist_ok=True)
  if self.index is not None:
   faiss.write_index(self.index,str(path/'vectors.faiss'))
   (path/'vector_chunks.json').write_text(json.dumps(self.chunks,ensure_ascii=False),encoding='utf-8')
 def load(self):
  import faiss
  path=DATA/'indexes';self.index=faiss.read_index(str(path/'vectors.faiss'))
  self.chunks=json.loads((path/'vector_chunks.json').read_text(encoding='utf-8'))
 def search(self,query,k=5):
  if self.index is None or not self.chunks:return []
  q=np.asarray(self.embedder().encode([query],normalize_embeddings=True),dtype='float32')
  scores,ids=self.index.search(q,min(k,len(self.chunks)))
  return [dict(self.chunks[int(i)],score=float(s)) for s,i in zip(scores[0],ids[0]) if i>=0]

import time
from .bm25_store import BM25Store
from .graph_retriever import GraphRetriever
def fuse(ranked_lists,k=5,constant=60):
 merged={}
 for source,results in ranked_lists.items():
  for rank,item in enumerate(results,1):
   key=item['id'];entry=merged.setdefault(key,dict(item,rrf_score=0.0,retrievers=[]))
   entry['rrf_score']+=1/(constant+rank);entry['retrievers'].append(source)
 return sorted(merged.values(),key=lambda x:x['rrf_score'],reverse=True)[:k]
class HybridRetriever:
 def __init__(self,chunks,vector=None,graph=None):
  self.bm25=BM25Store(chunks);self.vector=vector;self.graph=graph or GraphRetriever()
 def search(self,query,k=5,use_vector=True,use_bm25=True,use_graph=False):
  start=time.perf_counter();groups={}
  if use_vector and self.vector is not None:groups['vector']=self.vector.search(query,k)
  if use_bm25:groups['bm25']=self.bm25.search(query,k)
  if use_graph:groups['graph']=self.graph.search(query,k)
  return fuse(groups,k),{'elapsed_ms':round((time.perf_counter()-start)*1000,2),'counts':{name:len(items) for name,items in groups.items()}}

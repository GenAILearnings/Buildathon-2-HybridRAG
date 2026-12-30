import json,time
from src.config import DATA
from src.vector_store import VectorStore
from src.hybrid_retriever import HybridRetriever
questions=json.loads(open('tests/evaluation_questions.json',encoding='utf-8').read())
chunks=json.loads((DATA/'processed'/'chunks.json').read_text(encoding='utf-8'))
v=VectorStore([]);v.load();h=HybridRetriever(chunks,v)
for name,vector,bm25 in [('vector',True,False),('bm25',False,True),('hybrid',True,True)]:
 durations=[];hits=0
 for q in questions:
  start=time.perf_counter();results,_=h.search(q['question'],use_vector=vector,use_bm25=bm25)
  durations.append((time.perf_counter()-start)*1000);hits+=bool(results)
 print(name,'queries with results',hits,'/',len(questions),'mean latency ms',round(sum(durations)/len(durations),2))
print('Relevance, citation correctness and language consistency require human-labelled expected evidence; not automatically scored.')

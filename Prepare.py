import json
from pathlib import Path
from src.scraper import prepare
from src.chunking import chunks_from_records,save
from src.config import DATA
from src.vector_store import VectorStore
from src.graph_builder import build
records=prepare()
chunks=chunks_from_records(records)
save(chunks)
print(f'Source pages: 1; schemes/sections: {len(records)}; actual chunks: {len(chunks)}; target: 375–400')
print('Missing fields:',{key:sum(not r.get(key) for r in records) for key in ['benefits','eligibility','required_documents','published_date','contact_officer']})
print('Duplicates removed by record key; no synthetic padding. Status: historical/current unverified.')
if chunks:
 v=VectorStore(chunks);v.build();v.save();print('FAISS saved')
try:print('Neo4j records:',build(records))
except Exception as e:print('Neo4j optional:',type(e).__name__)

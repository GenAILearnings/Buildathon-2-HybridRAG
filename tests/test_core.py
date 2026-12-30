from src.scraper import extract,clean
from src.chunking import chunks_from_records
from src.bm25_store import BM25Store,tokenize
from src.hybrid_retriever import fuse,HybridRetriever
from src.graph_retriever import GraphRetriever
def sample():
 return {'id':'abc','scheme_name':'Seed Village Scheme','description':'Paddy seed support for Tamil Nadu farmers','scheme_type':'State','source_url':'https://example.org','retrieved_date':'2026-12-30','status':'Unverified','section':'Tamil Nadu'}
def test_clean():assert clean(' a  \n b ')=='a b'
def test_exclude_kerala():
 html='<h2>Tamil Nadu</h2><h3>Seed Village Scheme</h3><p>Paddy support for farmers and seed production in Tamil Nadu.</p><h2>Kerala</h2><h3>Insurance</h3><p>Other state only</p>'
 r=extract(html);assert r and all('Kerala' not in x['description'] for x in r)
def test_chunks_metadata():
 c=chunks_from_records([sample()],max_words=8,overlap=2);assert c and all(x['source_url']=='https://example.org' for x in c)
def test_tamil():assert tokenize('நெல் விதை மானியம்')
def test_bm25():
 c=chunks_from_records([sample()]);assert BM25Store(c).search('Paddy')
def test_fusion():
 a={'id':'x','text':'paddy'};r=fuse({'a':[a],'b':[a]});assert len(r)==1 and len(r[0]['retrievers'])==2
def test_toggles():
 c=chunks_from_records([sample()]);h=HybridRetriever(c)
 r,stats=h.search('Paddy',use_vector=False,use_bm25=False,use_graph=False);assert r==[] and stats['counts']=={}
 r,stats=h.search('Paddy',use_vector=False,use_bm25=True,use_graph=False);assert 'bm25' in stats['counts']
def test_graph_fallback(monkeypatch):
 monkeypatch.setattr('src.graph_retriever.connect',lambda:None)
 assert GraphRetriever().search('paddy')==[]

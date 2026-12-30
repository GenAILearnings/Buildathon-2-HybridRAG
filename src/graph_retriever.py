from .graph_builder import connect
class GraphRetriever:
 def search(self,query,k=5):
  try:
   driver=connect()
   if driver is None:return []
   try:
    with driver.session() as session:
     rows=session.run('MATCH (s:Scheme)-[:APPLIES_TO_CROP]->(c:Crop) WHERE toLower(s.name) CONTAINS toLower($term) OR toLower(s.description) CONTAINS toLower($term) RETURN s,c.name AS crop LIMIT $limit',term=query[:120],limit=max(1,min(k,20)))
     return [{'id':r['s']['id'],'scheme_name':r['s']['name'],'text':r['s']['description'][:1400],'source_url':r['s']['source_url'],'retrieved_date':r['s']['retrieved_date'],'status':r['s']['status'],'score':1.0,'graph_relation':'APPLIES_TO_CROP: '+r['crop']} for r in rows]
   finally:driver.close()
  except Exception:return []

# Learning Guide: Hybrid RAG + Neo4j for Tamil Nadu Agri Schemes

## 1. What I set out to learn

Build a Tamil-first agricultural information assistant while learning each stage of a real AI application: data collection, cleaning, chunking, embeddings, retrieval, graph relationships, grounded generation, user interface, tests and deployment preparation.

The goal is **learning by implementation**, not claiming a production-ready agricultural advisory service.

## 2. Technology concepts in simple language

| Technology | What it does | Example in this project |
|---|---|---|
| Python | Connects the application components | Runs the scraper and retrieval pipeline |
| Requests | Downloads source HTML | Reads the TNAU scheme page |
| BeautifulSoup | Parses HTML elements | Extracts paragraphs, tables and headings |
| Markdown/JSON | Stores readable and structured data | Scheme content and metadata |
| Chunking | Divides long text into searchable passages | Each passage keeps source metadata |
| Sentence Transformers | Turns text into numeric embeddings | Tamil/English question vectors |
| FAISS | Finds semantically similar vectors | A query about seed support retrieves related passages |
| BM25 | Scores keyword matches | An exact scheme name matches the source wording |
| Neo4j | Stores nodes and evidence-backed edges | Scheme → APPLIES_TO_CROP → Paddy |
| RRF | Combines ranked retrieval lists | A passage ranked highly by two methods gains weight |
| LLM API | Writes an answer using evidence | Explains supported facts in the selected language |
| Streamlit | Creates the interface | Topic cards, chat and source references |
| Docker | Packages runtime services | App and Neo4j containers |
| Pytest | Checks program behavior | Tests chunk metadata and retrieval toggles |

## 3. End-to-end learning sequence

### Stage 1: Architecture
- Separate UI, source processing, indexes, graph, retrieval and generation.
- **Learning:** Separation of concerns makes debugging easier.
- **Verify:** Inspect project folders and module imports.

### Stage 2: Data collection
- Scrape TNAU paddy content, preserve URLs and retrieval dates, exclude other-state schemes.
- **Learning:** HTML pages mix relevant content with navigation, headers and unrelated sections.
- **Verify:** Review `data/processed/schemes.json` and `tn_agri_schemes.md` manually.
- **Observed issue:** Repeated `HOME | ABOUT US | CONTACT US` titles show that cleaning needs improvement.

### Stage 3: Chunking and search
- Create chunks with stable IDs and metadata.
- Compare semantic similarity (FAISS) and exact-term matching (BM25).
- **Learning:** Semantic similarity and lexical matching solve different problems.
- **Verify:** Ask both Tamil and English questions; inspect returned chunk IDs.

### Stage 4: Knowledge Graph
- Store supported Scheme and Crop nodes with `APPLIES_TO_CROP` edges.
- **Learning:** Relationships must be supported by source evidence, not guessed.
- **Verify:** Run a read-only Cypher query after successful Neo4j connectivity.
- **Observed issue:** A `NoneType` connection indicated configuration/driver initialization trouble. YAML syntax and credentials were also debugging topics.

### Stage 5: Hybrid retrieval and generation
- Fuse vector, BM25 and optional graph evidence.
- Use a grounded answer prompt and show source references.
- **Learning:** Retrieval quality is distinct from answer quality; citations need validation.
- **Verify:** Disable one retrieval method at a time and compare results.

### Stage 6: Streamlit experience
- Build a Tamil-first interface, language selector, agricultural theme, chat and paddy calendar.
- **Learning:** A farmer-facing application must minimize technical clutter.
- **Verify:** Check mobile layout, single-frame chat, clear button and source display.
- **Observed issue:** A `chat_title` NameError occurred during UI refactoring; stale code references needed removal.

### Stage 7: Operations and evaluation
- Configure `.env`, Docker Compose, Pytest and evaluation scripts.
- **Learning:** Passing unit tests does not establish production readiness.
- **Verify:** Validate Compose YAML, test local app, and record retrieval metrics.

## 4. Conceptual Q&A for revision

**Q1. What is RAG?**  
A. Retrieval-Augmented Generation combines external evidence retrieval with language-model answer generation.

**Q2. Why not ask an LLM directly?**  
A. A general model may not know the exact source or current scheme rules. Retrieval supplies traceable context, although it still needs validation.

**Q3. What is an embedding?**  
A. A numerical representation of text used for similarity comparisons.

**Q4. How does FAISS differ from BM25?**  
A. FAISS searches numeric vectors for semantic similarity; BM25 ranks lexical term matches.

**Q5. Why use both?**  
A. Exact scheme names and paraphrased questions may benefit from different retrieval methods.

**Q6. What is chunking?**  
A. Splitting long source material into smaller searchable sections while keeping provenance.

**Q7. Why do stable IDs matter?**  
A. They help trace results and compare retrieval behavior across runs.

**Q8. What is a Knowledge Graph?**  
A. A graph of entities and evidence-backed relationships, such as a scheme applying to a crop.

**Q9. What is Cypher?**  
A. Neo4j's graph query language. Parameterized queries are safer than unrestricted generated queries.

**Q10. What is RRF?**  
A. Reciprocal Rank Fusion combines ranked lists using contributions such as `1/(60 + rank)`.

**Q11. What is grounding?**  
A. Restricting factual answers to supplied supporting evidence.

**Q12. Can prompting guarantee no hallucinations?**  
A. No. Source validation, abstention rules, citation checks and testing are also needed.

**Q13. Why retain retrieval dates?**  
A. They indicate when source content was collected, not necessarily when the scheme was published or updated.

**Q14. What happens if Neo4j is offline?**  
A. The optional graph path should return no graph results while vector and BM25 retrieval remain usable.

**Q15. Why compare Tamil and English queries?**  
A. Multilingual embedding and tokenization quality can vary between languages.

**Q16. What does a 375-chunk target mean?**  
A. An assignment target; it must not be reached by fabricating or duplicating source content.

**Q17. What does a passing unit test prove?**  
A. Only the behavior covered by that test, not the accuracy of all real-world answers.

**Q18. Why show an uncertainty warning?**  
A. Old scheme details may no longer reflect current eligibility, subsidy or application conditions.

**Q19. What should be stored in `.env`?**  
A. Local configuration and credentials; never commit the real file to GitHub.

**Q20. What is the next engineering improvement?**  
A. Clean navigation artifacts, review source boundaries, label evaluation data and verify current official notifications.

## 5. Practice exercises

1. Inspect five JSON records and check whether the title describes a real scheme.
2. Search for the same scheme name in Tamil and English; compare returned chunks.
3. Disable BM25, then vector search, and note which evidence changes.
4. Disconnect Neo4j and verify graceful fallback.
5. Ask an unanswerable question and check whether the chatbot abstains.
6. Check whether displayed citations point to the actual source URL.
7. Review a historical subsidy amount and ensure it is not labelled current.
8. Record latency and retrieval result coverage for each retrieval mode.

## 6. Learning reflection

**What this project demonstrates:** Practical experience connecting multiple retrieval methods, handling multilingual queries, designing a source-aware user interface and debugging environment/configuration issues.

**What remains to be learned:** Robust extraction from complex HTML, trustworthy source freshness checks, fine-grained graph relationships, labelled evaluation metrics, prompt-output validation, and deployment security.

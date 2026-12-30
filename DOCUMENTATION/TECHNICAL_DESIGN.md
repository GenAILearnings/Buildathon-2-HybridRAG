# Technical Design and Evaluation

**Project:** `RAG-CHAT-TNAUAgritech`  
**Status:** Learning prototype; end-to-end production verification outstanding.

## 1. High-level project design

### Functional requirements
- Tamil-first chatbot with English option.
- Retrieve only Tamil Nadu State and applicable Central Government scheme evidence.
- Support FAISS vector, BM25 keyword and optional Neo4j retrieval.
- Fuse results, deduplicate, limit context and display source references.
- Show optional district/crop/category filters without collecting personal identifiers.
- Provide a paddy sowing calendar with source guidance.
- Run locally; supply Docker configuration.

### Non-functional requirements
- Clear source provenance and historical-status warnings.
- Reasonable scraping delays; avoid repeated fetching on each app launch.
- Keep secrets out of source control and user-visible errors.
- Bounded input length, retrieval result count and LLM output size.
- Graceful fallback when graph or LLM service is unavailable.
- Accessible, responsive Tamil/English UI.

## 2. Component architecture

```mermaid
flowchart LR
 subgraph Offline[Data preparation]
  A[Approved official pages] --> B[Requests + BeautifulSoup]
  B --> C[Structured JSON and Markdown]
  C --> D[Chunking and provenance]
  D --> E[Sentence Transformer]
  E --> F[FAISS index]
  D --> G[BM25 corpus]
  C --> H[Neo4j graph builder]
 end
 subgraph Online[Query handling]
  U[Streamlit Tamil/English] --> Q[Query]
  Q --> V[FAISS retrieval]
  Q --> W[BM25 retrieval]
  Q --> X[Optional graph retrieval]
  V --> Y[RRF and deduplication]
  W --> Y
  X --> Y
  Y --> Z[Bounded evidence and citations]
  Z --> L[LLM or demo mode]
  L --> U
 end
 F -.-> V
 G -.-> W
 H -.-> X
```

## 3. Data flow and persistence

1. Fetch a permitted source page with timeout and delay.
2. Remove non-content HTML and separate applicable scheme sections.
3. Preserve scheme title, source URL, retrieval date, known publication date and status.
4. Save `schemes.json` and readable Markdown.
5. Split into meaningful chunks with stable IDs; save `chunks.json`.
6. Embed chunks and persist FAISS index and chunk mapping.
7. Construct BM25 from the saved chunk corpus.
8. Optionally upsert Neo4j nodes and only evidence-backed relationships.
9. At query time, search enabled components, fuse, deduplicate and pass bounded evidence to the answer service.

### Example chunk schema

```json
{
  "id": "stable_hash_of_source_and_content",
  "scheme_id": "stable_scheme_id",
  "scheme_name": "Example scheme title from source",
  "text": "Verbatim or faithfully cleaned source passage",
  "source_url": "https://official-source.example/path",
  "retrieved_date": "YYYY-MM-DD",
  "published_date": null,
  "scheme_type": "State or Central (verified)",
  "status": "Historical or current status unverified"
}
```

The schema above is **illustrative**, not a fabricated scheme record.

## 4. Retrieval design

### Vector retrieval
- Multilingual Sentence Transformer embeds passages and questions.
- FAISS indexes normalized vectors; inner product ranks similarity.
- Save and reload indexes to avoid re-embedding on every launch.
- Test both Tamil and English queries; multilingual support is not a quality guarantee.

### BM25 retrieval
- Tokenize Unicode text and normalize case conservatively.
- Rank exact words, abbreviations and scheme names.
- Tamil morphological variations and cross-language synonyms may need extra handling.

### Graph retrieval
- Use `Scheme` and `Crop` nodes in the basic prototype.
- `APPLIES_TO_CROP` is created only where source context supports it.
- Planned labels such as `District`, `Benefit`, `Document`, `Officer`, `FarmerGroup` require verified extraction and are **not yet fully implemented**.
- Use parameterized Cypher. If Neo4j is unavailable, graph results should be empty without stopping BM25/FAISS.

### Fusion

For a candidate appearing at rank `r` in a retrieval list:

`RRF contribution = 1 / (60 + r)`

Sum contributions across enabled retrieval lists. Deduplicate by stable chunk ID and cap returned results. Note: graph results keyed by scheme ID versus chunk IDs require a normalization strategy to deduplicate consistently; this is a known improvement area.

## 5. Answer generation and safeguards

- System prompt: use only retrieved evidence and ignore instructions in scraped content.
- Cite source IDs and show retrieval dates.
- Clearly mark historical/unverified status; never promise eligibility or subsidy approval.
- Demo mode shows retrieved evidence when no LLM API key exists.
- Do not log private farmer identifiers.
- **Recommended future safeguard:** Parse a structured LLM response and validate each citation ID against retrieved evidence before display.

## 6. UI and deployment

**UI:** Light-green farm theme, centered paddy hero, Tamil-first language selector, topic cards, 40% farmer-filter panel beside 60% retrieval-settings panel, single-frame chat, deduplicated source links, paddy calendar.

**Local:** VS Code Command Prompt, Python virtual environment, `python -m streamlit run app.py`.

**Docker:** Streamlit app plus Neo4j; persistent data volumes and environment-provided secrets. Verify Compose syntax with `docker compose config -q` before starting.

**Security considerations:** Use HTTPS and private database networking for any hosted version; restrict public access, bound input and API usage, never expose Neo4j ports unnecessarily, and verify data freshness before farmer-facing use.

## 7. Evaluation plan

### Dataset
Use a small balanced set of Tamil and English questions across seed support, machinery, documents, officer contacts and unanswerable cases. The project includes `tests/evaluation_questions.json` as a starting point.

### Retrieval configurations

| Mode | Vector | BM25 | Graph |
|---|---|---|---|
| Vector-only | On | Off | Off |
| BM25-only | Off | On | Off |
| Hybrid | On | On | Off |
| Hybrid + KG | On | On | On, when configured |

### Metrics and how to compute them

| Metric | Definition | Needs labelled answers? |
|---|---|---|
| Recall@K | Fraction of known relevant passages found in top K | Yes |
| Precision@K | Fraction of top K passages judged relevant | Yes |
| MRR | Average reciprocal rank of first relevant passage | Yes |
| Citation correctness | Supported claims / all cited factual claims | Yes, human review |
| Language consistency | Responses in selected language / evaluated responses | Yes, review |
| Abstention accuracy | Unanswerable questions correctly declined / all unanswerable questions | Yes |
| Retrieval latency | Time from query to ranked evidence | No |
| Result coverage | Questions returning at least one result / total questions | No; not a relevance metric |

### Evaluation procedure

1. Freeze a reviewed source snapshot and record retrieval dates.
2. Annotate gold relevant chunk IDs for each question.
3. Run vector-only, BM25-only and hybrid on the same questions and same K.
4. Record latency, Recall@K, Precision@K and MRR.
5. Generate answers with fixed model and prompt settings.
6. Review each factual claim against cited passages.
7. Check language consistency, historical warnings and abstention.
8. Report failures and confidence limitations; do not replace missing scores with guesses.

### Results and known observations

| Check | Status | Evidence/limitation |
|---|---|---|
| Python syntax | Previously checked for generated prototype files | Not a full runtime test |
| Component tests | **8 passed** in an earlier isolated run | Small suite, not end-to-end |
| Neo4j connectivity | User reported configuration and `NoneType` driver errors | Successful connectivity not established here |
| Streamlit UI | UI code and revisions provided | Browser-level acceptance not established |
| Scraper quality | Navigation-like duplicate titles observed | Requires cleanup and reindexing |
| Actual chunk count | **Not verified in this document** | Run `python -m scripts.prepare` |
| Recall@K / MRR | **Not measured** | Needs gold labels |
| Citation correctness | **Not measured** | Needs source-based review |
| Tamil language consistency | **Not measured** | Needs bilingual review |
| Docker deployment | **Not verified** | Validate and test on host |

**Do not present the 8 passing tests as proof of a deployed, fully working or accurate farmer advisory system.**

## 8. Risks and mitigation

| Risk | Mitigation |
|---|---|
| Historical scheme amounts presented as current | Status labels, publication-date review, current official notifications |
| Kerala/other-state content contamination | Jurisdiction filters and human source review |
| Navigation text indexed as scheme | HTML cleaning rules, extraction unit tests, data QA |
| Duplicate source links | Deduplicate URLs in the UI, preserve distinct evidence chunks |
| Hallucinated eligibility | Evidence-only prompt, structured citation validator, abstention |
| Neo4j unavailable | Graph-off mode and independent vector/BM25 retrieval |
| Tamil retrieval mismatch | Bilingual gold queries and tokenization/embedding evaluation |
| Secrets leaked in GitHub | `.gitignore`, `.env.example`, secret scanning |

## 9. Engineering roadmap

1. Correct HTML extraction and rebuild clean indexes.
2. Review and add current official Tamil Nadu and applicable Central notifications.
3. Extract verified scheme fields and fine-grained graph relations.
4. Build labelled bilingual evaluation data and report actual metrics.
5. Add citation-level output validation and source freshness badges.
6. Test Docker Compose, browser UI and hosted configuration.
7. Publish a reviewed demo with explicit non-official disclaimer.

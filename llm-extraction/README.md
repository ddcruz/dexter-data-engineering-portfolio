# LLM-Assisted Legal Docket Extraction Pipeline

This project demonstrates an end-to-end pipeline that turns messy legal filings into structured case metadata for downstream analytics, search, and RAG workflows.

It is designed to showcase that I can build practical extraction systems under real-world constraints:
- ingest semi-structured court PDFs
- normalize unstructured text into Pydantic-backed JSON
- validate extracted output with business rules
- keep the pipeline modular enough to swap LLM providers
- support future PACER, NYSCEF, and semantic search integrations

## What It Does

- Reads PACER-style PDFs from `data/raw/`
- Extracts docket text from each PDF
- Calls an LLM to produce structured case metadata
- Validates schema and temporal consistency
- Writes clean JSON to `data/processed/`
- Logs failures to `data/logs/`
- Optionally indexes extracted records to Pinecone using Voyage embeddings

## Provider Adapter Layer

The extraction layer now supports provider switching with retries and deterministic JSON settings:

- `LLM_PROVIDER=openai|anthropic|gemini`
- `LLM_API_KEY=...`
- `MODEL_NAME=...`
- `LLM_TIMEOUT_SECONDS=60`
- `LLM_MAX_RETRIES=3`

Retries automatically trigger on 429 and 5xx responses using exponential backoff.

## Evaluation Harness

Use golden files in `data/golden/` and predictions in `data/processed/`:

```bash
py -3 evaluate.py
```

The harness generates an evaluation report under `data/eval/` with:

- precision/recall/F1 for scalar fields
- precision/recall/F1 for parties
- precision/recall/F1 for events
- failure analytics (missing prediction, invalid JSON)

## Semantic Indexing (Pinecone + Voyage)

Enable semantic indexing during pipeline runs by setting:

- `ENABLE_SEMANTIC_INDEXING=true`
- `VOYAGE_API_KEY=...`
- `VOYAGE_EMBED_MODEL=voyage-3-lite`
- `PINECONE_API_KEY=...`
- `PINECONE_HOST=...` (for example: `my-index-xxxx.svc.us-east1-gcp.pinecone.io`)
- `PINECONE_NAMESPACE=legal-dockets`

When enabled, each processed case is chunked, embedded via Voyage, and upserted to Pinecone.

## PACER and NYSCEF Scrapers

The project now includes scraper scaffolds that normalize docket metadata and optionally persist raw payloads.

- PACER scraper module: `src/scrapers.py` via `PacerScraper`
- NYSCEF scraper module: `src/scrapers.py` via `NyscefScraper`

Authentication connector hooks are included in `src/scrapers.py` for production integration:

- `bootstrap_session()` now wires login/session bootstrap when endpoint credentials are configured
- `refresh_auth_token()` now wires OAuth client-credentials refresh when OAuth settings are configured
- secure header injection (`X-Request-Id`, `Cache-Control: no-store`) on outbound requests
- token-expiry guard that can trigger refresh before scraping

Environment settings for concrete auth integration:

- PACER OAuth: `PACER_OAUTH_TOKEN_ENDPOINT`, `PACER_OAUTH_CLIENT_ID`, `PACER_OAUTH_CLIENT_SECRET`, `PACER_OAUTH_SCOPE`
- PACER session bootstrap: `PACER_LOGIN_ENDPOINT`, `PACER_USERNAME`, `PACER_PASSWORD`, `PACER_SESSION_COOKIE_NAME`
- NYSCEF OAuth: `NYSCEF_OAUTH_TOKEN_ENDPOINT`, `NYSCEF_OAUTH_CLIENT_ID`, `NYSCEF_OAUTH_CLIENT_SECRET`, `NYSCEF_OAUTH_SCOPE`
- NYSCEF session bootstrap: `NYSCEF_LOGIN_ENDPOINT`, `NYSCEF_USERNAME`, `NYSCEF_PASSWORD`, `NYSCEF_SESSION_COOKIE_NAME`

If OAuth/bootstrap settings are not provided, scrapers keep backward compatibility with static tokens/cookies from env.

Run a PACER scrape:

```bash
py -3 scrape_pacer.py --url https://example.com/pacer-docket --output pacer_example
```

Run a NYSCEF scrape:

```bash
py -3 scrape_nyscef.py --url https://example.com/nyscef-docket --output nyscef_example
```

Both scripts save source payloads to `data/raw/scraped/` and return normalized keys such as:

- `court`
- `case_number`
- `case_title`
- `docket_entries`

You can replace the endpoint URLs and auth headers with your own PACER/NYSCEF integrations.

## Reproducible Workflow Command

Use one Make-like script to orchestrate scrape, synthetic generation, and evaluation:

```bash
py -3 workflow.py --run-all --synthetic-count 25 --synthetic-prefix workflow_case --write-golden-pair
```

`--run-all` skips the scrape step automatically when PACER/NYSCEF URLs are not supplied.
If scrape URLs are supplied but a scrape fails (for example, placeholder URLs returning 404), workflow captures the scrape error in summary and continues synthetic generation and evaluation.

Run specific steps only:

```bash
py -3 workflow.py --synthetic --synthetic-count 50 --evaluate
py -3 workflow.py --scrape --pacer-url https://example.com/pacer-docket --nyscef-url https://example.com/nyscef-docket
```

## Golden Evaluation Fixtures

Sample golden fixtures are now included under `data/golden/`:

- `sample_pacer_docket_1.json`
- `sample_nyscef_docket_1.json`

Matching sample prediction files are included under `data/processed/` so evaluation works out-of-the-box:

```bash
py -3 evaluate.py
```

## Synthetic Training Data Generation

You can generate synthetic extraction outputs for prompt tuning with:

```bash
py -3 generate_synthetic_data.py --count 50 --prefix synthetic_case
```

This writes deterministic synthetic records to `data/synthetic/` and can also emit paired
golden-style records for evaluation experiments.

## Why It Matters

This is the kind of pipeline I would use for legal, compliance, or regulated-document workflows where input quality is inconsistent and human review is expensive. The project shows extraction, validation, and orchestration patterns that map directly to production data engineering work.

## Tech Stack

Python, Pydantic, PyPDF2, Requests, pytest, and an LLM provider abstraction that can be wired to Claude, OpenAI, or Gemini.

## Next Extensions

- Implement concrete PACER/NYSCEF auth refresh and session bootstrap flows
- Add OCR-first pipeline branch for scanned filings
- Add citation-level extraction and judge-level enrichment
- Add dbt models for downstream litigation analytics

## Big Picture

The orchestration entrypoint is workflow.py.
It can run three stages:
Scrape PACER and NYSCEF dockets
Generate synthetic extraction data
Evaluate predictions against golden fixtures
So the project is built as a reproducible data loop: ingest or synthesize data, then score quality.

How The Workflow Runner Works

In workflow.py, the run_workflow function builds a summary object with:
scrape results
synthetic generation summary
evaluation summary
If you run run-all without URLs, scrape is intentionally skipped and marked with scrape_status = skipped_no_urls.
This is what makes your command in README reliable for demos and CI, even when external endpoints are not available.
Scraper Layer (PACER and NYSCEF)

Main implementation is in src/scrapers.py.
Public interface stays simple:
PacerScraper.scrape(url, output_name)
NyscefScraper.scrape(url, output_name)
Internally, both scrapers share base behavior:
bootstrap_session for cookie-based login setup
refresh_auth_token for OAuth token refresh
secure outbound headers including request id and no-store cache policy
retry logic for transient HTTP errors
auth retry handling on 401/403
Parsed output is normalized into a common shape:
court
case_number
case_title
docket_entries
Raw HTML and normalized JSON are saved under data/raw/scraped.
Concrete Auth Utilities

Auth mechanics live in src/auth.py:
OAuthClientCredentials handles client-credentials token fetch/refresh with retry/backoff
SessionBootstrapClient performs login and extracts the session cookie
EnvSecretLoader reads secrets from environment variables
This keeps auth logic reusable and keeps scraper classes focused on scraping/parsing.
Extraction Layer

LLM extraction is in src/extraction.py.
Flow:
Build strict schema-guided prompt
Call provider abstraction
Parse response JSON
Validate into Pydantic model
It also strips markdown fences before JSON parse to handle common LLM output formatting.
Pipeline Runner

Batch PDF processing is in src/pipeline.py.
For each raw PDF:
extract text
run LLM extraction
validate output
write processed JSON
optionally semantic-index output
Errors are logged per file so bad cases do not stop the full run.
Evaluation Harness

Metrics are in src/evaluation.py.
It compares golden vs processed JSON and computes precision/recall/F1 for:
scalar case fields
parties
events
It also tracks failure analytics like missing predictions and invalid JSON.
Reports are emitted to data/eval as timestamped JSON.
Synthetic Data Generation

Synthetic generator logic is in src/synthetic_data.py.
CLI wrapper is generate_synthetic_data.py.
It creates deterministic legal-like case records and can optionally write matching golden pairs for evaluation experiments.
Tests

Auth behavior: tests/test_auth.py
Scraper parsing and auth hooks: tests/test_scrapers.py
Workflow orchestration: tests/test_workflow.py
Evaluation: tests/test_evaluation.py

## Quick usage

Install dependencies in your active environment and run targeted tests:
py -3.11 -m pip install -r requirements.txt
py -3.11 -m pytest tests/test_auth.py tests/test_scrapers.py tests/test_workflow.py

Reproducible all-in-one run:
py -3.11 workflow.py --run-all --synthetic-count 25 --synthetic-prefix workflow_case --write-golden-pair

How execution flows

1. CLI arguments are parsed in llm-extraction/workflow.py.
2. The orchestrator calls run_workflow and initializes a summary object with started_at_utc, scrapes, scrape_status, synthetic, and evaluation.
3. Because run-all is set, the scrape stage is considered first.
4. Since no PACER/NYSCEF URLs were passed, scrape is skipped and scrape_status becomes skipped_no_urls in llm-extraction/workflow.py.
5. Synthetic generation runs next via generate_synthetic_dataset from llm-extraction/src/synthetic_data.py.
6. It writes 25 records to the synthetic output directory configured in llm-extraction/src/config.py, using names like workflow_case_0001.json.
7. Because write-golden-pair is enabled, the same synthetic records are also written to the golden directory by llm-extraction/src/synthetic_data.py.
8. Evaluation then runs via evaluate_predictions in llm-extraction/src/evaluation.py.
9. Evaluation compares files in golden vs processed, computes scalar/party/event precision-recall-F1, and writes a timestamped report JSON to the eval directory.
10. The final summary JSON is printed to stdout by llm-extraction/workflow.py.

What files are produced

1. Synthetic output files from llm-extraction/src/synthetic_data.py:
llm-extraction/data/synthetic/.gitkeep (directory location)
2. Golden paired files (because of write-golden-pair):
llm-extraction/data/golden/sample_pacer_docket_1.json (same folder, additional generated files)
3. Evaluation report output:
llm-extraction/data/eval/.gitkeep (directory location, timestamped report file is created there)

Important behavior detail

run-all does not fail when scrape URLs are missing; it intentionally skips scrape and still runs synthetic + evaluation. That logic is in llm-extraction/workflow.py.

alternate run with scrape URLs and the exact trace
py -3.11 workflow.py --run-all --pacer-url https://example.com/pacer-docket --nyscef-url https://example.com/nyscef-docket --pacer-output pacer_demo --nyscef-output nyscef_demo --synthetic-count 25 --synthetic-prefix workflow_case --write-golden-pair

Step-by-step execution path

1. Entry and argument parsing
The command is parsed in llm-extraction/workflow.py.

2. Workflow orchestration starts
run_workflow initializes a summary object with scrape, synthetic, and evaluation sections in llm-extraction/workflow.py.

3. PACER scrape is invoked
Because pacer-url is provided, workflow constructs PacerScraper and calls scrape in llm-extraction/src/scrapers.py.

4. NYSCEF scrape is invoked
Because nyscef-url is provided, workflow constructs NyscefScraper and calls scrape in llm-extraction/src/scrapers.py.

5. Auth client wiring happens during scraper initialization
Each scraper attempts to configure OAuth and session bootstrap clients from env settings loaded through llm-extraction/src/config.py, and helper classes in llm-extraction/src/auth.py.
If settings are incomplete, it safely falls back to static token/cookie env values.

6. Before request, authenticated context is prepared
In fetch_raw, the scraper calls auth context checks in llm-extraction/src/scrapers.py:

7. Session cookie expiry check and optional bootstrap_session call

8. Token expiry check and optional refresh_auth_token call

9. Secure outbound headers are applied
The request header builder injects X-Request-Id and Cache-Control no-store in llm-extraction/src/scrapers.py, then sends the GET request.

10. Retry and auth recovery behavior
If response is 401 or 403, scraper clears session cookie and tries token refresh path; if transient 429 or 5xx, it retries with exponential backoff, all in llm-extraction/src/scrapers.py.
OAuth and session bootstrap calls themselves also retry in llm-extraction/src/auth.py.

11. Raw HTML output is saved
After a successful fetch, save_raw_payload writes raw source HTML files under data/raw/scraped from llm-extraction/src/scrapers.py.
With your output flags, examples are:
- llm-extraction/data/raw/scraped/pacer_demo_pacer.html
- llm-extraction/data/raw/scraped/nyscef_demo_nyscef.html

12. Normalized scrape JSON is produced
parse_html extracts normalized fields court, case_number, case_title, docket_entries and save_result_json writes JSON in llm-extraction/src/scrapers.py.
With your output flags, examples are:
- llm-extraction/data/raw/scraped/pacer_demo_pacer.json
- llm-extraction/data/raw/scraped/nyscef_demo_nyscef.json

13. Synthetic and evaluation still run
Because run-all is set, synthetic generation runs in llm-extraction/src/synthetic_data.py, then evaluation runs in llm-extraction/src/evaluation.py.

14. Final summary is printed
workflow prints a JSON summary including scrapes and scrape_status completed from llm-extraction/workflow.py.

What auth.py contributes specifically

1. OAuthClientCredentials in llm-extraction/src/auth.py:
Fetches and refreshes access tokens from token endpoint, tracks expiry, retries on transient failures.

2. SessionBootstrapClient in llm-extraction/src/auth.py:
Posts login payload, extracts Set-Cookie for the configured cookie name, tracks cookie expiry.

3. EnvSecretLoader in llm-extraction/src/auth.py:
Provides env-based secret retrieval so scrapers can read OAuth and login secrets cleanly

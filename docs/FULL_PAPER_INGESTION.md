# Full-Paper Ingestion

ResearchCritic now includes a dependency-free parser for text extracted from PDFs, Markdown papers, and simple LaTeX sources.

The parser does not attempt to replace a dedicated PDF or LaTeX pipeline. Its role is to create a conservative section map and evidence cards before model analysis.

Full-text ingestion is the preferred path for formal ResearchCritic reports. Abstract-only input should be treated as a triage mode because it cannot verify whether experiments, baselines, ablations, tables, appendices, or limitations support the authors' claims.

## CLI

If the paper was discovered by ResearchCritic, the discovery command already tries to download open PDFs, extract text into `texts/`, and create digest files in `digests/`:

```bash
researchcritic discover \
  "LLM agent self improvement reflection self-evolution" \
  --out-dir paper_discovery/agent_self_evolution \
  --since-year 2024 \
  --max-results 30
```

Then run a full-text sectioned analysis directly:

```bash
researchcritic --workspace ./workspace deepseek-analyze-discovered \
  --discovery-dir paper_discovery/agent_self_evolution \
  --paper-index 1 \
  --api-key-file /path/to/deepseek_key \
  --model deepseek-v4-pro \
  --thinking \
  --max-tokens-per-section 4500 \
  --out reports/p001_fulltext_review.md
```

For a manually extracted text file, build a digest:

```bash
researchcritic paper-digest \
  --paper paper_text.md \
  --out digests/paper_digest.md \
  --json-out digests/paper_digest.json
```

## What It Extracts

- likely paper sections such as abstract, introduction, related work, method, experiments, limitations, conclusion
- section line ranges
- evidence-rich sentences that mention datasets, baselines, ablations, metrics, results, limitations, or numeric findings

## Recommended Use

Use `paper-digest` before sectioned generation:

1. Prefer open PDFs or author-provided full text over abstracts.
2. Extract paper text from PDF or download LaTeX source.
3. Run `researchcritic paper-digest` if a digest was not already created during discovery.
4. Inspect whether method and experiment sections were detected.
5. Use the digest to guide sectioned analysis.
6. Regenerate weak sections after adding missing paper sections or tables.

## Limitations

- It does not parse PDF layout, tables, or figures directly.
- It works best after text has already been extracted cleanly.
- It marks candidate evidence; the model must still critically evaluate whether the evidence supports the claim.

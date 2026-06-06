# Paper Discovery

ResearchCritic can discover recent papers from open scholarly sources and save them into a local folder before analysis.

The default goal is full-text analysis. Metadata and abstracts are saved for triage, but when a source exposes an open PDF, ResearchCritic downloads it, extracts text, and builds a digest so the model can audit methods, tables, experiments, limitations, and appendices rather than relying on the abstract.

## Sources

The stable implemented sources are:

- arXiv API: metadata search and open PDF download
- Semantic Scholar Graph API: metadata search, venue/year filtering, and open-access PDF links

ResearchCritic also documents the following top CS publication sources for future connector expansion:

- OpenReview: ICLR, NeurIPS, ICML, TMLR, and many workshop tracks
- ACL Anthology: ACL, EMNLP, NAACL, COLING, TACL
- CVF Open Access: CVPR, ICCV, WACV, and related computer vision proceedings
- PMLR: ICML, AISTATS, UAI, and other ML proceedings
- DBLP: broad CS bibliography metadata

Only open-access PDFs are downloaded. Paywalled papers are represented by metadata and links only.

Semantic Scholar may rate-limit unauthenticated requests. Set `SEMANTIC_SCHOLAR_API_KEY` or `S2_API_KEY` for more reliable discovery. If one source fails, ResearchCritic records the error in `metadata.json` and `index.md` and continues with other sources.

## Default Time Window

By default, discovery uses the current year minus two as `--since-year`. On June 6, 2026, that means `2024`.

## CLI

```bash
researchcritic discover \
  "LLM agent self improvement reflection self-evolution" \
  --out-dir paper_discovery/agent_self_evolution \
  --since-year 2024 \
  --max-results 30 \
  --venue-profiles ai_ml,nlp \
  --sources arxiv,semantic_scholar
```

Output folder:

```text
paper_discovery/agent_self_evolution/
├── metadata.json
├── index.md
├── abstracts/
│   └── 001_title.md
├── texts/
│   └── 001_title.txt
├── digests/
│   └── 001_title_digest.md
└── pdfs/
    └── 001_title.pdf
```

If `pdftotext` is installed, ResearchCritic automatically extracts downloaded PDFs into `texts/` and creates section/evidence digests in `digests/`.

Run full-text analysis directly from the discovery folder:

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

`--paper-index` is one-based and follows the order in `metadata.json` and `index.md`. This command requires `local_text`; if the selected paper has no extracted text, rerun discovery with PDF download enabled and install `pdftotext`.

## Venue Profiles

Built-in profiles:

- `ai_ml`: NeurIPS, ICLR, ICML, AAAI, IJCAI, JMLR, TMLR, UAI, AISTATS
- `nlp`: ACL, EMNLP, NAACL, COLING, TACL, Findings of ACL
- `cv`: CVPR, ICCV, ECCV, WACV, TPAMI
- `data_ir`: SIGKDD, KDD, SIGIR, WWW, WSDM, ICDE, SIGMOD, VLDB, PVLDB
- `systems`: OSDI, SOSP, NSDI, USENIX ATC, EuroSys, ASPLOS, ISCA, MICRO, HPCA, SIGCOMM
- `security`: USENIX Security, IEEE Symposium on Security and Privacy, CCS, NDSS, ACSAC
- `pl_se`: PLDI, POPL, OOPSLA, ICSE, FSE, ASE, ISSTA
- `hci_graphics`: CHI, UIST, CSCW, SIGGRAPH, SIGGRAPH Asia

Use `--venue-profiles all` to search all built-in venue names.

## Recommended Workflow

1. Run `researchcritic discover` with the research direction.
2. Inspect `index.md`.
3. Prefer papers with `local_pdf`, `local_text`, and `local_digest`.
4. Use `deepseek-analyze-discovered` for selected papers so the model receives metadata, full text, and digest/evidence cards.
5. Use abstract-only analysis only for low-confidence triage when full text is unavailable.
6. Store PaperMemory cards and generate a survey.

## Limitations

- Semantic Scholar venue strings can be inconsistent; venue filtering is conservative.
- arXiv papers may not map cleanly to top venues.
- Downloaded PDFs still need text extraction before full-paper analysis.
- PDF text extraction requires `pdftotext`; without it, PDFs and abstracts are still saved.
- Some official venue sites do not provide simple unauthenticated search APIs; connector support should be added source by source.

# ResearchCritic

Repository: `skill-Paper-research-and-analysis`

ResearchCritic is a reviewer-grade AI Skill for scientific literature criticism and evidence-grounded survey generation. It is designed for researchers who need to move beyond paper summaries and perform serious early-stage research planning.

If you only want the lightweight installable Skill, use the sibling folder:

```text
/media/mlivs/HDD14T/SKILL/researchcritic
```

This repository is the mature open-source toolkit version.

Most paper-analysis assistants answer: "What does this paper say?"

ResearchCritic asks harder questions:

- What scientific problem is the paper really trying to solve?
- Do the experiments actually support the central claims?
- Are the baselines strong, fair, and current?
- Do the ablations prove the proposed mechanism?
- Are the metrics aligned with the real research objective?
- Which conclusions are supported, overstated, or unproven?
- What hidden limitations create future research opportunities?

## What It Produces

- A Markdown single-paper critical analysis report.
- A compact paper memory card for future synthesis.
- A Markdown literature survey generated from previously analyzed papers.
- Research gaps, experimental recommendations, and thesis/proposal-ready paragraphs.

## Full-Text First

ResearchCritic is designed for full-paper critique, not abstract summarization. When an open-access PDF is available, the recommended path is:

1. discover papers from a research direction
2. download open PDFs
3. extract full text into `texts/`
4. build section/evidence digests in `digests/`
5. run sectioned full-text analysis

Abstract-only analysis is useful for triage, but it must be treated as low-confidence because it cannot verify experiment details, tables, ablations, limitations, or statistical claims.

## Core Workflow

ResearchCritic always follows a two-stage workflow:

1. Establish a fixed research frame:
   - research field
   - core scientific question
   - scenario characteristics
   - analysis goal
2. Route the task:
   - single-paper critical analysis
   - literature survey generation
   - background update
   - optional file save/load actions

This background-first design prevents shallow generic summaries and lets the model judge whether a paper is actually useful for the user's research problem.

## Quick Start

Use the complete copy-ready specification:

- [`ResearchCritic_Skill.md`](./ResearchCritic_Skill.md)

Or assemble the modular prompt files:

- [`prompts/system_prompt.zh.md`](./prompts/system_prompt.zh.md)
- [`prompts/single_paper_template.zh.md`](./prompts/single_paper_template.zh.md)
- [`prompts/literature_survey_template.zh.md`](./prompts/literature_survey_template.zh.md)

For tool/function calling:

- [`schemas/openai_tools.json`](./schemas/openai_tools.json)
- [`schemas/gpt_actions.openapi.yaml`](./schemas/gpt_actions.openapi.yaml)

## Install the Local Toolkit

The repository also includes a lightweight Python toolkit for prompt assembly, state management, arXiv metadata search, safe file operations, and OpenAI-compatible model calls.

```bash
git clone https://github.com/YOUR_ORG/skill-Paper-research-and-analysis.git
cd skill-Paper-research-and-analysis
python3 -m pip install -e .
```

If your system Python is externally managed, create a virtual environment first.

The toolkit has no mandatory model SDK dependency. It can call OpenAI-compatible chat APIs through the Python standard library. Installing `researchcritic[openai]` enables the official OpenAI SDK path.

## CLI Workflow

Set a research frame:

```bash
researchcritic --workspace ./workspace frame set \
  --domain "LLM agents and autonomous self-improvement" \
  --question "How can language agents improve through reflection without unsupported or regressive strategies?" \
  --scenario "Early-stage literature review using arXiv metadata and paper text." \
  --goal "Critically triage papers and identify rigorous research gaps."
```

Search arXiv without Google Scholar:

```bash
researchcritic arxiv-search "language agents reflexion verbal reinforcement learning" \
  --max-results 5 \
  --out-dir arxiv_results
```

Discover recent papers from arXiv plus top CS venue metadata and download open PDFs:

```bash
researchcritic discover \
  "LLM agent self improvement reflection self-evolution" \
  --out-dir paper_discovery/agent_self_evolution \
  --since-year 2024 \
  --max-results 30 \
  --venue-profiles ai_ml,nlp
```

Analyze a discovered open-access paper from its extracted full text and digest:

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

Build a section/evidence digest from extracted paper text:

```bash
researchcritic paper-digest \
  --paper paper_text.md \
  --out digests/paper_digest.md \
  --json-out digests/paper_digest.json
```

Build a one-shot model request:

```bash
researchcritic --workspace ./workspace analyze-request \
  --paper arxiv_results/01_reflexion__language_agents_with_verbal_reinforcement_learning.md \
  --base-dir . \
  --out request.json
```

Run DeepSeek or another OpenAI-compatible provider:

```bash
researchcritic deepseek-run \
  --request-json request.json \
  --api-key-file /path/to/deepseek_key \
  --model deepseek-v4-pro \
  --thinking \
  --out report.md
```

## Recommended High-Quality Mode: Sectioned Generation

For serious research use, prefer sectioned full-text generation over one-shot generation. A full ResearchCritic report is long and intellectually dense; asking a model to produce the entire report in one call can make later sections generic or inconsistent. Sectioned generation calls the model once per report section and passes the previous sections, paper metadata, extracted full text, and optional digest/evidence cards as context.

```bash
researchcritic --workspace ./workspace deepseek-sectioned-analysis \
  --paper arxiv_results/01_reflexion__language_agents_with_verbal_reinforcement_learning.md \
  --base-dir . \
  --api-key-file /path/to/deepseek_key \
  --model deepseek-v4-pro \
  --thinking \
  --max-tokens-per-section 3000 \
  --out reports/reflexion_sectioned.md
```

Why this mode is better:

- each section receives a precise objective
- experiment criticism gets its own model budget
- limitation discovery is less likely to collapse into generic wording
- previous conclusions are carried forward as context
- partial `.part.md` files make long runs recoverable and inspectable

See [`docs/SECTIONED_GENERATION.md`](./docs/SECTIONED_GENERATION.md) for details.
See [`docs/FULL_PAPER_INGESTION.md`](./docs/FULL_PAPER_INGESTION.md) for paper text digestion.
See [`docs/PAPER_DISCOVERY.md`](./docs/PAPER_DISCOVERY.md) for automatic paper discovery and open PDF download.

## Deployment Targets

ResearchCritic can be deployed as:

- an OpenAI GPT
- an OpenAI-compatible API assistant
- a local/self-hosted chat workflow
- a Hugging Face Space or hosted prompt project
- a Codex-style Skill

The prompt-only Skill can be used without Python. The Python toolkit is provided for mature open-source workflows that need reproducible prompt assembly, local state, arXiv discovery, safe file tools, and model-call orchestration.

## Why It Is Different

ResearchCritic is intentionally stricter than normal literature-summary prompts. It requires:

- evidence coverage assessment
- claim-evidence calibration
- experiment and benchmark criticism
- baseline fairness checks
- ablation and mechanism validation
- limitation severity grading
- research opportunity extraction
- multi-paper memory for survey generation

The goal is to reduce literature-review workload while preserving the intellectual standard expected from a strong human researcher or top-conference reviewer.

## Open-Source Quality Bar

Before publishing or modifying the Skill, run the prompt-level evaluations in [`evals/`](./evals/):

- background gate behavior
- abstract-only evidence limitation
- full-paper critical analysis
- multi-paper memory
- survey synthesis
- save-action confirmation

## Privacy

Do not upload confidential manuscripts, private review assignments, unpublished data, or sensitive research materials to external model providers unless you have permission and the deployment environment satisfies your privacy requirements.

## Citation

If you use ResearchCritic in academic work or open-source research tooling, cite this repository using [`CITATION.cff`](./CITATION.cff).

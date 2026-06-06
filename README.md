# PhD-Level-Paper-Research-and-Analysis-Agent

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![OpenAI Compatible](https://img.shields.io/badge/API-OpenAI--compatible-orange.svg)](./schemas/openai_tools.json)
[![Full-Text Analysis](https://img.shields.io/badge/Mode-Full--Text%20Evidence-purple.svg)](./docs/FULL_PAPER_INGESTION.md)

**ResearchCritic: a full-text, reviewer-grade agent for scientific paper analysis, evidence auditing, and literature synthesis.**

PhD-Level-Paper-Research-and-Analysis-Agent is an open-source research agent for the early stage of scientific work: reading papers, judging evidential strength, identifying methodological weaknesses, and converting accumulated paper analyses into structured literature reviews. The project is built around one methodological premise: useful literature analysis is not summarization. A research assistant must determine whether a paper's experiments, baselines, metrics, ablations, statistics, and limitations actually support the claims being made.

The agent therefore treats each paper as an object of scientific scrutiny. It establishes a fixed research frame, ingests full paper text whenever available, decomposes the analysis into reviewer-style sections, and produces both a detailed critique and a compact paper memory card for cross-paper synthesis.

## Problem

Most LLM-based paper tools remain shallow at the point where researchers need rigor most. They typically extract abstracts, restate claimed contributions, list experimental results, and generate generic limitations. This is insufficient for PhD-level research work, where the central questions are methodological and evidential:

- Does the paper solve the scientific problem it claims to solve, or only improve a proxy metric?
- Are the baselines fair with respect to compute, context length, external memory, data access, tools, and tuning?
- Do ablations establish the necessity of the proposed mechanism?
- Are reported gains statistically reliable, reproducible, and robust across settings?
- Are the metrics aligned with the intended research objective?
- Which conclusions are supported, overstated, or not demonstrated by the evidence?
- What new research questions become visible after the paper's limitations are audited?

This project is designed to address these gaps through a full-text, evidence-grounded, sectioned analysis workflow.

## Evidence Audit Matrix

ResearchCritic evaluates papers across seven evidence dimensions. These dimensions are designed to force the model away from generic summaries and toward explicit scientific judgment.

| Dimension | Core question |
|---|---|
| Scientific problem | What is the real scientific problem, and is it important, testable, and well-posed? |
| Empirical support | Do the experiments actually support the central claim, or only demonstrate a narrow proxy? |
| Baseline fairness | Are baselines current and fair with respect to data, tools, context length, external memory, token/compute budget, and tuning? |
| Mechanism evidence | Do ablations isolate the proposed mechanism, or only show that the full system works? |
| Metric validity | Do the reported metrics reflect the intended research objective and real deployment constraints? |
| Statistical reliability | Are results supported by repeated runs, variance, confidence intervals, significance tests, and robustness checks? |
| Research opportunity | Which limitations, confounders, or failed assumptions create actionable follow-up research? |

## Core Contribution

The project provides a reproducible agent framework for rigorous scientific literature analysis:

- **Full-text first ingestion**: discovers papers, downloads open-access PDFs, extracts full text, and builds section/evidence digests before formal analysis.
- **Research-frame conditioning**: requires the user to define the research field, core scientific question, scenario characteristics, and analysis goal before evaluation.
- **Sectioned reviewer workflow**: generates each major report section with a separate model call, giving experiment auditing, limitation discovery, and research-idea extraction dedicated reasoning budget.
- **Evidence calibration**: separates author claims, paper evidence, critical judgment, and unknowns caused by missing evidence.
- **Experimental validity audit**: checks metrics, baselines, ablations, statistics, failure cases, compute/token budget, context/memory fairness, and alternative explanations.
- **Paper memory cards**: stores structured representations of analyzed papers for later literature survey generation.
- **Survey synthesis**: organizes accumulated papers by problem, method family, evidence strength, consensus, disagreements, and open research opportunities.

## Produced Research Artifacts

For each analysis workflow, the project can produce:

- reviewer-style Markdown paper critique reports
- section maps and evidence-card digests from extracted full text
- compact PaperMemory cards for later synthesis
- literature survey reports organized by scientific problem and method family
- research-gap logs with concrete validation experiments
- reproducible request payloads and model-output examples for evaluation

## Why It Is Different

The design is intentionally stricter than conventional paper-summary agents.

| Common paper-summary agents | This project |
|---|---|
| Summarize abstracts and claimed contributions | Audits whether claims are supported by full-text evidence |
| Treat reported metrics as sufficient evidence | Checks metric alignment, proxy failure, and practical meaning |
| List baselines without questioning fairness | Audits compute, token budget, memory, oracle information, and tuning |
| Produce generic limitations | Ranks limitations by their effect on the core conclusion |
| Generate one-shot long reports | Uses sectioned generation with dedicated budget for each reasoning task |
| Analyze papers independently | Builds paper memory cards for cross-paper synthesis |
| Stop at "what the paper says" | Extracts testable research gaps and validation experiments |

At the system level, the agent can operate as a complete early-stage research assistant: given a research direction, it can discover recent open papers, download accessible full texts, produce detailed critique reports, retain paper memories, and synthesize a research-area survey.

## System Workflow

```text
Research direction
  -> paper discovery from arXiv / open scholarly metadata / top CS venue sources
  -> open PDF download
  -> full-text extraction
  -> section map and evidence-card digest
  -> sectioned LLM critique
  -> reviewer-grade Markdown report
  -> PaperMemory card
  -> cross-paper literature survey
```

Abstract-only analysis remains available for triage, but formal reports should use full text whenever accessible.

## What the Repository Contains

- Complete Skill/custom-GPT specification
- Chinese runtime system prompt and report templates
- OpenAI-compatible tool schemas
- Python CLI for state management, prompt assembly, paper discovery, PDF download, text extraction, digest generation, and model calls
- Sectioned generation pipeline for high-quality long reports
- Evaluation rubric, sample tasks, and model-output examples
- Documentation for GitHub, Hugging Face, API, and local deployment

## Quick Start

Install the local toolkit:

```bash
git clone https://github.com/YOUR_ORG/PhD-Level-Paper-Research-and-Analysis-Agent.git
cd PhD-Level-Paper-Research-and-Analysis-Agent
python3 -m pip install -e .
```

Set a research frame:

```bash
researchcritic --workspace ./workspace frame set \
  --domain "LLM agents and autonomous self-improvement" \
  --question "How can language agents improve through reflection without unsupported or regressive strategies?" \
  --scenario "Full-text analysis of recent self-evolving agent papers." \
  --goal "Critically evaluate whether experimental evidence supports the central claims and identify research gaps."
```

Discover recent papers and download open PDFs:

```bash
researchcritic discover \
  "LLM agent self improvement reflection self-evolution" \
  --out-dir paper_discovery/agent_self_evolution \
  --since-year 2024 \
  --max-results 30 \
  --venue-profiles ai_ml,nlp
```

Run full-text sectioned analysis on a discovered paper:

```bash
researchcritic --workspace ./workspace deepseek-analyze-discovered \
  --discovery-dir paper_discovery/agent_self_evolution \
  --paper-index 1 \
  --api-key-file /path/to/provider_key \
  --model deepseek-v4-pro \
  --thinking \
  --max-tokens-per-section 4500 \
  --out reports/p001_fulltext_review.md
```

The same pipeline works with any OpenAI-compatible provider that supports chat completions.

## Documentation Map

- Full Skill/custom-GPT specification: [`ResearchCritic_Skill.md`](./ResearchCritic_Skill.md)
- System prompt: [`prompts/system_prompt.zh.md`](./prompts/system_prompt.zh.md)
- Single-paper template: [`prompts/single_paper_template.zh.md`](./prompts/single_paper_template.zh.md)
- Literature survey template: [`prompts/literature_survey_template.zh.md`](./prompts/literature_survey_template.zh.md)
- Paper discovery: [`docs/PAPER_DISCOVERY.md`](./docs/PAPER_DISCOVERY.md)
- Full-paper ingestion: [`docs/FULL_PAPER_INGESTION.md`](./docs/FULL_PAPER_INGESTION.md)
- Sectioned generation: [`docs/SECTIONED_GENERATION.md`](./docs/SECTIONED_GENERATION.md)
- Evaluation results: [`evals/eval_results.md`](./evals/eval_results.md)

## Example Result

The repository includes a full-text selected-section evaluation on:

`BenchTrace: A Benchmark for Testing Reflection Ability and Controlled Evolution in LLM Agents`

The generated report audits full-text evidence including tables, figures, FAR/Score alignment, baseline fairness, statistical reliability, and alternative explanations:

[`evals/model_outputs/benchtrace_deepseek_v4_pro_fulltext_selected.md`](./evals/model_outputs/benchtrace_deepseek_v4_pro_fulltext_selected.md)

## Deployment Targets

The project can be used as:

- an OpenAI GPT / custom assistant
- an OpenAI-compatible API agent
- a local command-line research workflow
- a Hugging Face repository or Space
- a Codex-style Skill
- a component inside a lab literature-review pipeline

## Open-Source Quality

The repository includes:

- Apache-2.0 license
- citation metadata
- contribution guide
- security policy
- CI workflow
- test suite
- prompt and tool schemas
- evaluation artifacts

Before publishing a fork or release, run:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 tests/run_stdlib_tests.py
python3 /path/to/quick_validate.py ./researchcritic
rg -n "sk-[A-Za-z0-9]{20,}|DEEPSEEK_API_KEY=|api_key[[:space:]]*=" . || true
```

## Privacy and Responsible Use

Do not upload confidential manuscripts, unpublished data, private peer reviews, patient data, or proprietary research materials to external model providers unless the deployment environment is approved for that use. The agent is intended to support research judgment, not replace human peer review or fabricate citations.

## Citation

If you use this project in academic work or research tooling, cite the repository using [`CITATION.cff`](./CITATION.cff)

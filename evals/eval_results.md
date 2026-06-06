# Evaluation Results

This file records concrete model runs used to improve ResearchCritic.

## 2026-06-06: DeepSeek V4 Pro Smoke Test

Configuration:

- Provider: DeepSeek OpenAI-compatible API
- Model: `deepseek-v4-pro`
- `reasoning_effort`: `high`
- `thinking`: enabled
- Paper source: arXiv API metadata, no Google Scholar
- Paper: `Reflexion: Language Agents with Verbal Reinforcement Learning`
- Input coverage: title, authors, arXiv metadata, abstract only

Observed strengths:

- Correctly treated the input as abstract-only evidence.
- Downgraded report confidence instead of pretending to have read the full paper.
- Identified the central attribution problem: true self-improvement vs. prompt engineering, sampling budget, or benchmark overfitting.
- Proposed concrete follow-up experiments, including fixed-budget baselines and placebo memory.
- Produced a useful paper memory card for later survey generation.

Observed issue:

- First one-shot run repeated the research-frame confirmation before the report, rather than starting directly with the report template.

Fix applied:

- `ResearchCriticAgent.analysis_messages()` now explicitly instructs the model to start directly with `## 论文分析报告：[论文标题]`.
- `ResearchCriticAgent.survey_messages()` now explicitly instructs the model to start directly with `## 1. 领域全景与细分方向`.

## 2026-06-06: Sectioned Generation Added

Reason:

- One-shot generation can make later sections weaker or more generic.
- High-quality scientific critique benefits from separate model calls for evidence coverage, experiment audit, limitation discovery, scoring, and research planning.

Implementation:

- Added `researchcritic.sectioned`.
- Added CLI command `deepseek-sectioned-analysis`.
- Each section receives a section-specific objective and prior generated context.
- Partial output is written to `.part.md` after each section.

Expected benefit:

- Stronger section-level reasoning.
- Easier recovery from long model runs.
- Easier manual review and regeneration of weak sections.

## 2026-06-06: Sectioned DeepSeek V4 Pro Selected-Section Test

Configuration:

- Provider: DeepSeek OpenAI-compatible API
- Model: `deepseek-v4-pro`
- Sections generated: `4,7,10,11`
- `max_tokens_per_section`: `1800`
- Paper: `Reflexion: Language Agents with Verbal Reinforcement Learning`
- Input coverage: arXiv metadata and abstract only

Observed strengths:

- Section 4 focused tightly on experimental validity rather than drifting into a generic paper summary.
- It explicitly criticized missing baseline details, inference-budget fairness, variance, significance testing, and reproducibility.
- Section 7 produced paper-specific limitations instead of generic "more experiments needed" wording.
- Section 10 proposed concrete follow-up experiments, including fixed-token-budget comparisons and placebo reflection controls.
- Section 11 produced a useful structured memory card with relevance and confidence fields.

Observed limitations:

- `1800` tokens per section is enough for quick validation but tight for production-quality sections 10 and 11.
- Production runs should use `2500-3500` tokens per section for long sections, especially research opportunities and paper memory cards.
- Because the test used only an abstract, confidence must remain low even if the critique is well structured.

Current recommendation:

- Use one-shot generation for quick triage.
- Use sectioned generation for serious research reading, group-meeting reports, thesis planning, or any paper with full method and experiment text.

## 2026-06-06: Full-Text Discovery-to-Analysis Test

Configuration:

- Provider: DeepSeek OpenAI-compatible API
- Model: `deepseek-v4-pro`
- `reasoning_effort`: `high`
- `thinking`: enabled
- Discovery source: arXiv API, no Google Scholar
- Paper: `BenchTrace: A Benchmark for Testing Reflection Ability and Controlled Evolution in LLM Agents`
- Input coverage: arXiv metadata, downloaded PDF, extracted full text, and generated digest/evidence cards
- Sections generated: `0,4,7,10,11`
- Output: `evals/model_outputs/benchtrace_deepseek_v4_pro_fulltext_selected.md`

Observed strengths:

- Correctly used the discovered metadata title instead of a placeholder.
- Cited full-text evidence including Table 1, Table 2, Table 3, Table 4, Table 5, Table 11, Table 12, Figure 2, Figure 3, Appendix D.4, FAR, Score, Qwen3-32B, GPT-4.1, Jericho, and AlfWorld.
- Audited whether FAR actually measures task success or only targeted failure avoidance.
- Explicitly distinguished proxy metric improvement from solving the core scientific problem.
- Flagged missing variance, confidence intervals, repeated runs, random seeds, and significance testing.
- Raised a strong alternative explanation: apparent self-evolution gains may come from extra context, external memory, token budget, or compute rather than better evolution mechanisms.
- Produced actionable follow-up experiments: cost-controlled comparisons, FAR ecological-validity tests, and oracle-reflection causal interventions.

Quality judgment:

- This run reaches the intended full-text ResearchCritic standard for selected sections.
- It is substantially stronger than abstract-only triage because it audits the actual experiment design and numerical evidence.
- A complete production report should run all sections with `3000-4500` tokens per section, and optionally regenerate section `4` with a higher budget for dense experimental papers.

Fixes applied after this test:

- `deepseek-analyze-discovered` added as a first-class CLI command.
- Discovery records now resolve paths robustly from relative discovery directories.
- Sectioned analysis now injects metadata and digest/evidence cards into each section call.
- Section prompts now enforce checks for baseline fairness, token/compute/memory budget, proxy metric alignment, statistical reliability, and strong alternative explanations.

# Sectioned Generation

ResearchCritic supports two generation modes:

- one-shot generation: one model call generates the full report
- sectioned generation: one model call generates one report section

For high-stakes research critique, sectioned generation is recommended.

## Why Sectioned Generation Improves Quality

A full ResearchCritic report requires many distinct reasoning operations:

- evidence coverage assessment
- scientific problem reconstruction
- contribution audit
- experiment and baseline criticism
- logical-chain inspection
- limitation discovery
- reviewer scoring
- research opportunity extraction
- paper memory card generation

In one-shot generation, later sections often become weaker because the model must allocate attention and output budget across the entire report. Sectioned generation gives each section a precise objective and a dedicated token budget.

## Context Strategy

For each section, the request includes:

- the complete ResearchCritic system prompt
- the fixed research frame
- the paper text, preferably extracted full text
- optional paper metadata from discovery
- optional paper digest and evidence cards
- the exact target section heading
- the section-specific objective
- previous generated content, truncated to a configurable character budget

This preserves continuity without asking the model to regenerate earlier sections.

## CLI Usage

```bash
researchcritic --workspace ./workspace deepseek-sectioned-analysis \
  --paper arxiv_results/01_reflexion__language_agents_with_verbal_reinforcement_learning.md \
  --base-dir . \
  --digest digests/reflexion_digest.md \
  --api-key-file /path/to/deepseek_key \
  --model deepseek-v4-pro \
  --thinking \
  --max-tokens-per-section 3000 \
  --context-chars 9000 \
  --out reports/reflexion_sectioned.md
```

If the paper came from `researchcritic discover`, use the full-text discovery shortcut instead:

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

During generation, ResearchCritic writes:

- `reports/reflexion_sectioned.md.part.md`: partial output after each section
- `reports/reflexion_sectioned.md`: final merged report after all sections finish

Recommended token budgets:

- abstract-only triage: `1200-1800` tokens per section
- full paper analysis: `3000-4500` tokens per section
- very dense experiment sections: regenerate section `4` with `4500-6000` tokens

To regenerate only selected sections:

```bash
researchcritic --workspace ./workspace deepseek-sectioned-analysis \
  --paper arxiv_results/01_reflexion__language_agents_with_verbal_reinforcement_learning.md \
  --base-dir . \
  --api-key-file /path/to/deepseek_key \
  --sections 4,7,10 \
  --out reports/reflexion_selected_sections.md
```

## When to Use One-Shot Generation

Use one-shot generation when:

- you only have an abstract
- cost is more important than quality
- you want a quick triage report
- you are testing model availability

## When to Use Sectioned Generation

Use sectioned generation when:

- you are reading a paper seriously
- you need a report for a research meeting, proposal, or thesis planning
- the paper includes full method and experiment sections
- you want strong experiment criticism and limitation discovery
- you need easier debugging and regeneration of weak sections

## Quality Review Checklist

After a sectioned report is generated, inspect:

- Section 0: Did it correctly downgrade confidence for missing evidence?
- Section 4: Did it audit baselines, metrics, ablations, and statistics?
- Section 4: Did it check token/compute budget, memory/context fairness, oracle information, and strong alternative explanations?
- Section 4: Did it distinguish proxy metrics from the real task objective and correlation from causation?
- Section 7: Are limitations specific to the paper, not generic?
- Section 8: Are scores consistent with evidence strength?
- Section 10: Are proposed research questions experimentally testable?
- Section 11: Is the paper memory card compact and useful for survey generation?

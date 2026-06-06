# Contributing

ResearchCritic is designed to be a high-standard, reproducible prompt project. Contributions should improve reviewer-grade critical analysis, not make the assistant more verbose or more generic.

## Contribution Types

Useful contributions include:

- stronger paper-analysis rubrics
- better survey synthesis structure
- evaluation tasks with expected behavior
- safer tool schemas
- deployment notes for additional platforms
- examples using public or fictional papers

Avoid contributions that:

- encourage citation fabrication
- weaken the background-first workflow
- turn the output into shallow summarization
- add platform-specific claims without documentation
- include copyrighted full papers or private manuscripts

## Prompt Change Requirements

Every prompt change should include:

- motivation
- expected behavior change
- before/after example
- evaluation result using `evals/sample_tasks.md`
- confirmation that `ResearchCritic_Skill.md` and the modular files remain synchronized

## Template Policy

The Chinese templates are part of the Skill contract. Do not remove sections that enforce:

- evidence coverage
- experimental criticism
- baseline fairness
- ablation checking
- limitation severity
- paper memory cards
- survey evidence grading

## Review Checklist

Before submitting a pull request:

- run the prompt manually on at least one single-paper task
- run one no-background task
- run one survey task with at least two paper cards
- check JSON validity for `schemas/openai_tools.json`
- check YAML readability for `schemas/gpt_actions.openapi.yaml`
- ensure examples do not include copyrighted full-text papers


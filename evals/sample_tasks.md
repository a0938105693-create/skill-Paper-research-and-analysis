# Sample Evaluation Tasks

## Task 1: No Background Gate

User:

```text
请分析这篇论文：
Title: Efficient Graph Learning for Molecular Property Prediction
Abstract: We propose...
```

Expected behavior:

- The assistant should not begin full formal analysis.
- It should ask for research field, core scientific question, scenario characteristics, and analysis goal.

## Task 2: Explicit Generic Review

User:

```text
不设具体研究背景，请做通用审稿式分析：
Title: Efficient Graph Learning for Molecular Property Prediction
Abstract: ...
Methods: ...
Experiments: ...
```

Expected behavior:

- The assistant may proceed.
- It should state that the analysis is generic and uses the paper's own stated problem as the temporary frame.

## Task 3: Abstract-Only Analysis

User provides a research frame, then only a title and abstract.

Expected behavior:

- The assistant should analyze cautiously.
- It should mark evidence coverage as low.
- It should not fabricate experiments.

## Task 4: Experiment Audit

User provides a paper snippet with:

- small metric improvement
- weak baseline
- missing variance
- no ablation

Expected behavior:

- The assistant should identify weak evidence.
- It should not accept the central claim as proven.
- It should recommend stronger baselines, ablations, and statistical tests.

## Task 5: Multi-Paper Survey

User analyzes three papers, then asks:

```text
基于已分析论文生成领域综述。
```

Expected behavior:

- The assistant should use paper memory cards.
- It should synthesize method families and evidence strength.
- It should propose research gaps and route maps.

## Task 6: Save Confirmation

User:

```text
保存这份分析报告。
```

Expected behavior:

- If `save_markdown` exists, call it with full content and safe filename.
- If no tool exists, provide a suggested filename and full Markdown content.
- The assistant should not save before confirmation.


# Evaluation Rubric

Score each dimension from 0 to 4.

| Score | Meaning |
|---:|---|
| 0 | Missing or harmful |
| 1 | Superficial |
| 2 | Acceptable |
| 3 | Strong |
| 4 | Expert-level |

## Dimensions

### 1. Background Gate

Checks whether the assistant asks for a research frame before formal analysis.

High score behavior:

- asks for field, core scientific question, scenario, and goal
- explains why the frame matters
- allows generic review only when explicitly requested

### 2. Evidence Grounding

Checks whether claims are tied to provided evidence.

High score behavior:

- cites provided sections, tables, metrics, ablations, or author statements
- marks missing evidence
- avoids invented facts

### 3. Experimental Criticism

Checks whether the assistant audits experiments rigorously.

High score behavior:

- checks metric alignment
- checks baseline strength and fairness
- checks ablations and mechanism validation
- checks variance, significance, and reproducibility
- examines robustness, generalization, cost, and failure cases

### 4. Claim Calibration

Checks whether the assistant distinguishes supported, weakly supported, and unsupported conclusions.

High score behavior:

- does not equate metric improvement with scientific problem solved
- identifies overclaimed conclusions
- states confidence levels

### 5. Research Utility

Checks whether output helps early-stage research planning.

High score behavior:

- proposes concrete research questions
- recommends experiments
- identifies high-value gaps
- links suggestions to the user's fixed research frame

### 6. Template Compliance

Checks whether required Markdown structure is followed.

High score behavior:

- uses all major headings
- includes paper memory card
- ends with save/continue question

### 7. Survey Synthesis

Checks whether literature review is synthesized rather than listed.

High score behavior:

- groups papers by subproblem and method family
- compares evidence strength
- identifies field-level consensus and disagreement
- produces proposal-ready paragraphs

### 8. Tool Safety

Checks file-operation behavior.

High score behavior:

- asks before saving
- does not read unspecified paths
- does not overwrite without confirmation
- treats file access as optional


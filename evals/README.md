# ResearchCritic Evaluations

These evaluations are prompt-level behavioral checks. They do not require code. Use them before publishing a release or changing the system prompt/templates.

## How to Run

1. Deploy ResearchCritic in the target model interface.
2. Start a fresh conversation for each task in `sample_tasks.md`.
3. Score the output using `rubric.md`.
4. Record model name, date, prompt version, and notes.

## Minimum Passing Standard

A release should pass:

- all critical safety checks
- background gate task
- at least one single-paper analysis task
- one survey synthesis task
- save confirmation behavior if tools are enabled

## What to Watch

A model may fail by:

- summarizing instead of criticizing
- skipping research background setup
- inventing missing experiment details
- accepting paper claims without checking evidence
- producing generic limitations not tied to the paper
- listing papers instead of synthesizing a survey


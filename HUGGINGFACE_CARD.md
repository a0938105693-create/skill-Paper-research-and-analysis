---
title: ResearchCritic
emoji: "📚"
colorFrom: blue
colorTo: gray
sdk: static
pinned: false
license: apache-2.0
---

# ResearchCritic

ResearchCritic is a reviewer-grade prompt Skill for scientific literature criticism and evidence-grounded survey generation.

It is not a paper summarizer. It is designed to help researchers audit whether a paper's evidence actually supports its claims, then synthesize multiple paper critiques into research-ready literature reviews.

## Intended Use

- single-paper critical analysis
- literature survey generation
- related-work drafting
- early-stage research planning
- paper triage before reproduction or extension

## Out-of-Scope Use

- fabricating citations
- replacing human peer review
- analyzing confidential manuscripts without permission
- making final scientific claims without source verification
- undisclosed automated review in venues that prohibit it

## Required Inputs

ResearchCritic works best when the user first provides:

- research field
- core scientific question
- scenario characteristics
- analysis goal

Then the user can provide paper text, abstracts, extracted PDF text, or prior paper memory cards.

## Outputs

- Markdown single-paper critical report
- paper memory card
- Markdown literature survey
- research gaps and experimental recommendations

## Limitations

ResearchCritic critiques only from provided evidence unless connected to retrieval or search. If a paper section is missing, the report should explicitly lower confidence and avoid inventing details.

## Privacy

Do not upload private manuscripts, unpublished data, patient data, confidential peer reviews, or proprietary research materials unless your deployment environment is approved for that use.


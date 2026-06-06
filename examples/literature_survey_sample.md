# Example: Literature Survey

This example assumes the conversation already contains three fictional paper memory cards.

## User

```text
基于已分析的三篇论文，生成领域综述。重点服务我的开题报告：低资源语音识别中自监督预训练是否真正提升跨域泛化。
```

## Paper Memory Inputs

```yaml
- paper_id: P01
  title: Contrastive Pretraining for Low-Resource Speech Recognition
  problem: Whether contrastive pretraining improves low-resource ASR.
  core_method: Dual utterance-level and phoneme-level contrastive objectives.
  key_evidence: WER improves over supervised baseline; small improvement over wav2vec-style baseline; limited ablation.
  main_weaknesses: No variance; no noisy or unseen-language-family evaluation.
  relevance_to_research_frame: High
  confidence: Medium

- paper_id: P02
  title: Noise-Robust Self-Supervised Speech Models
  problem: Whether self-supervised speech models generalize under noise.
  core_method: Noise augmentation during pretraining and robust fine-tuning.
  key_evidence: Reports WER under three noise conditions; compares with two baselines.
  main_weaknesses: Single language family; no deployment cost analysis.
  relevance_to_research_frame: High
  confidence: Medium

- paper_id: P03
  title: Cross-Lingual Adaptation for Low-Resource ASR
  problem: Whether multilingual pretraining transfers to unseen languages.
  core_method: Language-adaptive fine-tuning with shared phonetic units.
  key_evidence: Evaluates five languages including two unseen at pretraining time.
  main_weaknesses: Limited ablation on shared phonetic unit design.
  relevance_to_research_frame: High
  confidence: Medium
```

## Expected Assistant Behavior

The assistant should:

- synthesize by subproblem rather than list papers one by one
- identify three directions: contrastive pretraining, noise robustness, cross-lingual transfer
- grade evidence strength
- identify unresolved problems such as unified cross-noise-cross-language evaluation
- propose concrete research gaps and experiments
- produce proposal-ready Chinese paragraphs


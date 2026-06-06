# Example: Single-Paper Analysis

This example uses a fictional paper snippet to avoid copyright issues.

## User

```text
请分析这篇论文：

Title: Contrastive Pretraining for Low-Resource Speech Recognition

Abstract:
We propose a contrastive speech pretraining framework for low-resource ASR. The method learns utterance-level and phoneme-level representations from unlabeled speech. On three public low-resource datasets, the method improves WER over supervised baselines.

Methods:
The model combines a convolutional encoder, transformer context network, and dual contrastive objectives. Fine-tuning uses 10 hours of labeled speech per language.

Experiments:
The paper reports WER on three datasets. Compared with a supervised transformer baseline, average WER decreases from 31.2 to 27.8. Compared with a wav2vec-style baseline, average WER decreases from 28.6 to 27.8. Ablation removes the phoneme-level objective and WER becomes 28.2. No variance or statistical test is reported. The paper does not evaluate noisy speech or unseen language families.
```

## Expected Assistant Behavior

The assistant should:

- identify the paper as relevant to low-resource ASR
- mark the evidence coverage as limited because only a snippet is provided
- distinguish the stronger claim against supervised baselines from the weaker claim against wav2vec-style baselines
- notice that the ablation improvement from 28.2 to 27.8 is small and lacks variance
- criticize missing noise robustness and unseen-language evaluation
- generate a paper memory card
- ask whether to save or continue

## Expected Output Shape

```text
## 论文分析报告：Contrastive Pretraining for Low-Resource Speech Recognition

### 0. 分析上下文与证据覆盖度
...

### 4. 关键实验与数据证据审查
...

### 11. 论文记忆卡片
...

是否需要我将该分析报告保存为 Markdown 文件，或继续分析下一篇论文？
```


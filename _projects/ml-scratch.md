---
title: "ML from Scratch"
slug: ml-scratch
date: 2025-09-01
category: "ML/AI"
tags: [Python, NumPy, Matplotlib, Jupyter]
featured: true
status: "in-progress"
github: "https://github.com/CodeWithAN5H/ml-from-scratch"
demo: "https://github.com/CodeWithAN5H/ml-from-scratch/blob/main/notebooks/gpt2-tinystories.ipynb"
thumbnail: "/assets/images/project-placeholder.svg"
---

Educational implementation of core ML concepts without PyTorch/TensorFlow. Built to deeply understand backpropagation, automatic differentiation, and optimization algorithms.

## Overview

"ML from Scratch" is my journey to understand *how* deep learning frameworks work under the hood. Every component — autograd, layers, optimizers, training loops — is implemented in pure NumPy with zero ML library dependencies.

The philosophy: **if you can't build it, you don't understand it.**

## Implemented Components

### 1. Autograd Engine (`engine/value.py`)
Micrograd-style scalar autograd with dynamic computational graphs:
- `Value` class wrapping float + gradient + backward function
- Topological sort for reverse-mode differentiation
- Operator overloading (`+`, `-`, `*`, `/`, `**`, `@`, `tanh`, `relu`, `exp`, `log`)
- Gradient accumulation, zero-grad, detachment

```python
# Example: (x * w + b) -> tanh -> loss
x = Value(2.0)
w = Value(-3.0)
b = Value(6.88)
n = x * w + b
o = n.tanh()
loss = (o - Value(1.0)) ** 2
loss.backward()  # Gradients flow to x, w, b
```

### 2. Neural Network Layers (`nn/layers.py`)
Modular, composable layer abstractions:
- `Linear` — weight matrix + bias, Xavier/He/Kaiming init
- `Conv2D` — im2col + GEMM, supports stride/padding/dilation/groups
- `Embedding` — lookup table with padding_idx support
- `LayerNorm` / `RMSNorm` — learnable scale/shift, epsilon
- `Dropout` — training/eval mode, inplace option
- `Sequential` / `ModuleList` / `ModuleDict` — container modules
- `MultiHeadAttention` — scaled dot-product, causal mask, flash attention stub

### 3. Activations (`nn/activations.py`)
- Pointwise: ReLU, LeakyReLU, GELU (tanh approx), SiLU/Swish, Mish
- Normalization: Softmax (stable), LogSoftmax
- Attention: scaled_dot_product_attention (manual + flash stub)

### 4. Optimizers (`optim/optimizers.py`)
All with weight decay decoupling (AdamW-style):
- `SGD` — momentum, nesterov, dampening
- `Adam` / `AdamW` — bias correction, amsgrad variant
- `RMSprop` — centered, momentum
- `Lion` — evolutionary discovered optimizer
- Learning rate schedulers: CosineAnnealing, OneCycle, LinearWarmup

### 5. Losses (`losses/losses.py`)
- `CrossEntropyLoss` — label smoothing, ignore_index, weight
- `MSELoss` / `BCELoss` / `BCEWithLogitsLoss`
- `FocalLoss` — for class imbalance
- `ContrastiveLoss` / `TripletLoss` — metric learning

### 6. Training Loop (`train/trainer.py`)
Production-ready training harness:
- Mixed precision (FP16) with loss scaling
- Gradient accumulation
- Gradient clipping (norm/value)
- Checkpointing (best/last/every-N-epochs)
- Logging: TensorBoard, CSV, Weights & Biases stub
- Early stopping, model EMA
- Distributed data parallel (DDP) skeleton

## Mini GPT-2 Clone

The capstone: a ~10M parameter GPT-2 trained on TinyStories (~2M tokens).

**Architecture:**
- 6 layers, 6 heads, 384 dim, 1536 ff, 1024 context
- Rotary positional embeddings (RoPE)
- Grouped-query attention (GQA)
- SwiGLU feedforward
- RMSNorm pre-norm
- Tied embeddings

**Results:**
| Metric | Value |
|--------|-------|
| Train loss (final) | 1.23 |
| Val loss (final) | 1.31 |
| Params | 9.8M |
| Train time (T4 GPU) | ~45 min |
| Generation quality | Coherent 2-3 sentence stories |

## Notebooks

- `notebooks/01-autograd.ipynb` — Value engine deep dive
- `notebooks/02-layers.ipynb` — Building blocks
- `notebooks/03-optimizers.ipynb` — Optimizer comparison on Rosenbrock
- `notebooks/04-gpt2-tinystories.ipynb` — Full training run

## What I Learned

- **Backprop is just chain rule** — but implementing it reveals every assumption
- **Numerical stability matters** — log-sum-exp, gradient clipping, FP16 scaling
- **Initialization is critical** — He/Xavier for ReLU/GELU, orthogonal for RNNs
- **Optimizers are not magic** — Adam = momentum + adaptive LR per parameter
- **Transformer details** — RoPE, causal mask, KV cache, flash attention concepts

## Roadmap

- [ ] Flash Attention 2 implementation (triton)
- [ ] LoRA / QLoRA fine-tuning support
- [ ] ONNX export for inference deployment
- [ ] Benchmark suite vs PyTorch (speed, memory, numerics)
- [ ] Sphinx documentation with autodoc
- [ ] Publish to PyPI as `mlx` (micro-learning)

## Tech Stack

`Python` `NumPy` `Matplotlib` `Jupyter` `Triton (planned)` `ONNX (planned)`
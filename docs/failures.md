# Failures

## 2026-12-10 — Ollama has no rerank endpoint
Ollama only exposes generation and embedding APIs; there is no native rerank
endpoint (upstream issue open since March 2024). This forced the dual-tool
setup: Ollama for embeddings, llama.cpp `llama-server --reranking` for
reranking. Recorded as ADR #1.

## 2026-12-10 — Qwen3-Reranker GGUF failed to load
Two Qwen3-Reranker GGUF builds failed to load on the llama.cpp build at the
time with a tensor-count mismatch (311 vs 310). Switched to
bge-reranker-v2-m3 Q8_0, which loaded and scored correctly. Lesson: model
file and runtime version must be pinned and verified together — hence
models.lock.

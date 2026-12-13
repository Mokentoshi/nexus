# Performance notes

The initial average was 2.098 s per deterministic task including an intentional 550 ms per step. With 38 steps in 16 runs the deliberate delay alone accounts for about 1.31 s per task. No production throughput is inferred.

Vision trials used one installed Q4 model on the RTX 5070 Ti host. Ollama reported 636 tokens per point response including image input. There is no calibrated confidence score. Browser startup, model loading and cached inference make cold and warm runs materially different. See [raw trials](benchmarks/vision/20261213-135135.json).

Keep one model loaded, start at 4096 context and one inference at a time. Inspect free memory with nvidia-smi and residency with ollama ps. Try a smaller quantized model if RAM or VRAM is tight. Confirm the vision capability with a screenshot test. This client requests two minutes of residency. Use ollama stop with the exact model tag to evict a model you started. No GPU driver changes are needed for the deterministic path.

Next measurements should separate queueing, browser startup, inference, model cache hits, tool time and verification. SQL JSON snapshots and repeated SSE payloads scale poorly with long runs. Measure before raising the two-run cap.

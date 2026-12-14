---
name: rust-cuda
description: Build and integrate Rust + CUDA inference extensions (cudarc 0.19, NVRTC, cuBLAS, CUDA Graphs, PyO3 abi3) on Windows, modeled on rl_v2/rust_decode. Use when writing custom GPU inference kernels in Rust, exposing batched Rust decoders to Python via PyO3, or debugging cudarc/NVRTC/CUDA Graph builds on Windows.
---

# Rust CUDA Inference (`cudarc` + `PyO3`)

Reference implementation: `C:\Users\user\Documents\dev\rl_v2\rust_decode` (`Cargo.toml`, `src/lib.rs`, `src/engine.rs`, `src/weights.rs`, `src/config.rs`).

## 1. Crate & Feature Layout (`Cargo.toml`)

- Target `cdylib` (`crate-type = ["cdylib"]`) with `pyo3` `abi3-py310` so one compiled `.pyd` works across Python 3.10+.
- Enable `cudarc` `0.19` with `dynamic-loading` (avoids link-time `.lib` path fragility on Windows) and explicit CUDA version feature matching the installed toolkit (`cuda-12090`):
  ```toml
  [dependencies]
  pyo3 = { version = "0.23", features = ["extension-module", "abi3-py310"] }
  cudarc = { version = "0.19", default-features = false, features = ["std", "driver", "cublas", "nvrtc", "f16", "dynamic-loading", "cuda-12090"] }
  safetensors = "0.5"
  half = "2.4"
  serde = { version = "1", features = ["derive"] }
  serde_json = "1"
  ```

## 2. Context, cuBLAS Workspace & NVRTC Compilation

1. Create context, stream, and cuBLAS handle:
   - `CudaContext::new(device_id)` -> `ctx.new_stream()` -> `CudaBlas::new(stream.clone())`.
   - Preallocate a 4 MiB device workspace (`stream.alloc_zeros::<u8>(4 * 1024 * 1024)`) and bind it via `cublasSetWorkspace_v2(*blas.handle(), ws_ptr as *mut c_void, 4 * 1024 * 1024)` so CUDA Graph capture never triggers dynamic workspace allocations.
2. Compile embedded CUDA C (`include_str!("kernels.cu")`) at init via `cudarc::nvrtc::compile_ptx_with_opts`:
   - Resolve headers from `CUDA_PATH\include`, `CUDA_PATH_V12_9\include`, and fallback `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\include`.
   - Pin `-arch=compute_75` (Turing / Quadro RTX 5000) or target SM arch.
   - Load PTX once via `ctx.load_module(ptx)` and cache `CudaFunction` handles on the engine struct.

## 3. Weight Loading & Preallocated Buffers

- Parse `safetensors` in-memory (`from_safetensors_bytes`) and convert `F16`, `BF16` (`f32::from_bits((u16 as u32) << 16)`), or `F32` tensors to `Vec<half::f16>` before uploading to `CudaSlice<f16>`.
- Preallocate KV cache (`k_cache`, `v_cache`) and all activation/scratch `CudaSlice` buffers up front for `(max_bs, max_seq_len)` so decode steps perform **zero device allocations**.

## 4. CUDA Graph Capture for Decode

- Cache captured `CudaGraph` instances keyed by `(batch_size, ...)` (`decode_graphs_greedy`, `decode_graphs_logits`) so repeated autoregressive decode steps replay in a single launch with minimal CPU/Python overhead.
- Keep `#[pyclass(unsendable)]` on the PyO3 wrapper (`RustDecoder`) since `CudaStream` / `CudaGraph` state is bound to the owning thread/context.

## 5. Limitations & When Not to Use

- Custom `cudarc` engines (`rl_v2/rust_decode`) implement a specific model family's forward pass and kernel set (e.g. `MiniMindConfig` safetensors). Do **not** assume a custom `MiniMindEngine` can run arbitrary GGUF/Qwen architectures without implementing their full layer graph and quantization kernels; for off-the-shelf GGUF models (e.g. `Qwen3.5-9B`), use `llama-server` / `ollama` unless a dedicated Rust/Candle/GGUF runner is built.

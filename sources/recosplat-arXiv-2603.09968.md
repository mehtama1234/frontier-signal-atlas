# Primary Source Pin: ReCoSplat (`arXiv:2603.09968`)

- **Title**: *ReCoSplat: Online Feed-Forward Gaussian Splatting via Render-and-Compare*
- **Identifier**: `arXiv:2603.09968` (2026)
- **Authors**: Freeman Cheng, Botao Ye, Xueting Li, Junqi You, Fangneng Zhan, Ming-Hsuan Yang
- **Project Site**: https://freemancheng.com/ReCoSplat/
- **Inspection Scope**: `selected_sections_read` (verified core architecture, render-and-compare conditioning, hybrid KV-cache compression, and published RTX 6000 Ada throughput/memory and DL3DV PSNR tables)

## 1. Core Mechanisms

1. **Causal, Anytime Online Feed-Forward 3D Gaussian Splatting**: Reconstructs an explicit 3D Gaussian Splatting scene online from posed or unposed incoming image streams without offline global optimization.
2. **Render-and-Compare Conditioning**: Renders the accumulated explicit Gaussian scene at the estimated assembly pose and compares that render directly against the incoming observation, fixing train/inference pose distribution mismatch.
3. **Hybrid KV-Cache Compression**: Combines early-layer truncation with chunk-level selective retention to reduce KV-cache size by **>90%** for 100+ frame streams.

## 2. Published Throughput & Memory (RTX 6000 Ada, 224×224, Chunk Size 8)

- **Average speed across 256 views**: `45.1 FPS`
- **Speed at end of 256 views**: `41.1 FPS`
- **Average peak memory at 600 views**: `<12 GiB`
- **Baseline memory wall**: `AnySplat` exceeds `48 GB` at 256 views.

## 3. Published DL3DV Unposed-Uncalibrated Quality (PSNR, dB)

| Views | ReCoSplat (dB) | KV-Cache Baseline (dB) |
| --- | --- | --- |
| 32 views | `22.097` | `21.705` |
| 64 views | `21.774` | `21.302` |
| 128 views | `21.284` | `20.784` |
| 256 views | `20.220` | `19.819` |

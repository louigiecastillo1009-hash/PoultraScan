# Depth Anything V2 Small (ONNX, INT8)

* Source: https://huggingface.co/onnx-community/depth-anything-v2-small  (`onnx/model_quantized.onnx`)
* Upstream project: https://github.com/DepthAnything/Depth-Anything-V2 (Small = Apache-2.0; Base/Large/Giant are CC-BY-NC and are NOT used)
* File: `depth_anything_v2_small_int8.onnx`, 27,258,801 bytes, SHA-256 `fcf51f1b230362b28690bb9d1809bf0431f29cad20534e3f589bd7285547f20d`
* Downloaded 2026-12-12. Preprocessing: RGB, /255, ImageNet mean/std, sides multiples of 14 (see `preprocessor_config.json`).
* Output is RELATIVE inverse depth (affine-invariant). It is not metric.

Measured here (dev PC, CPU, 6 sample photos; NOT the Render 0.5 CPU / 512 MB target):
INT8 vs FP32 depth-map correlation 0.967-0.987 (252 px), 0.987-0.994 (364 px), 0.981-0.995 (518 px).
INT8 @252 px: ~0.2 s warm, ~0.6 s cold, process RSS +~95 MB while loaded (~36 MB retained after release).

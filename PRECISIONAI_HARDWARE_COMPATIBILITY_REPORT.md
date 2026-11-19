# PrecisionAI hardware compatibility and system requirements audit

Audit date: November 15, 2026 (America/Toronto). Project: `C:\Users\amanu\PrecisionAI`.

## 1. Executive summary

**The integrated model is YOLO11s, not YOLO11n.** `models/PHIAI_100K.onnx` is a single-class, FP32, fixed 320 × 320 detection export. Metadata, convolution dimensions, and weight inventory independently support the Small identification. The intended free Nano model is absent. No premium YOLO26 weights, export, or tier-selection implementation were found.

**No defensible, measured minimum or recommended GPU/CPU/RAM/VRAM configuration can yet be published.** Saved results demonstrate selected-frame detection and DirectML execution, but omit hardware identity, resource measurements, sustained latency distributions, and local-game performance comparisons. Fortnite evidence is capture of a **GeForce NOW stream**, not simultaneous local Fortnite rendering and AI inference. A provider list is not proof of a particular GPU being tested.

A dedicated GPU is not a code requirement. CPU inference and suitable DirectX 12 integrated GPUs are technically possible. Whether either provides usable detection alongside a particular game is unverified. There is no project evidence supporting a GTX 1660 Ti cutoff, and no reason to reject all weaker GPUs by name.

YOLO26 is a documented model family, not an inherently heavier premium tier. A Nano export can plausibly fit the same test hardware class as the intended free Nano model. Variant, output head, precision, resolution, and simultaneous gameplay must be fixed before requirements can be established.

This audit created only this report. It did not run capture/input experiments, change models, install dependencies, or alter application code. ONNX parsing, schema validation, shape inference, package metadata inspection, archive inventory, and saved-profile analysis were read-only. No fresh performance measurements were taken.

### Evidence labels used throughout

- **Verified:** Directly inspected artifact or actual saved test result; the verification scope is stated. A verified graph fact does not imply verified gameplay performance.
- **Technically Supported:** Source/runtime analysis supports the execution path; hardware performance has not been validated.
- **Estimated:** Proposed planning target, scenario, or projection requiring testing; not an established requirement.
- **Unknown:** Evidence is insufficient.

## 2. Actual model audit

| Property | Finding | Evidence status |
|---|---|---|
| Integrated artifact | `models/PHIAI_100K.onnx`, the only discovered model file outside dependencies | Verified: file inventory |
| Architecture | Ultralytics YOLO11s, single-class detection | Verified: graph inspection corroborates metadata |
| Intended free architecture | YOLO11n at 320 × 320 | Unknown: intended artifact absent; owner specification only |
| Size | 37,801,716 bytes; approximately 36.05 MiB | Verified: file size |
| SHA-256 | `68b0485139dc74bc13ac053d0c4d44b2e9df19e27a8ce29bf37e3c12552f7bd2` | Verified |
| Producer/export metadata | Ultralytics 8.4.208; export date November 10, 2026; description identifies YOLO11s trained on `/content/Fortnite-2/data.yaml` | Verified: embedded assertions, not independent training provenance |
| Format | ONNX IR 8, default-domain opset 18; ONNX checker passed | Verified: current parsing/validation |
| Input | `images`, float32 `[1,3,320,320]` | Verified |
| Output | `output0`, float32 `[1,5,2100]`; four center/size coordinates plus one class score | Verified: shape and decoder |
| Class | `Enemy`, class ID 0 | Verified: metadata and decoder |
| Graph | 318 ONNX nodes, including 88 Conv, 77 Sigmoid, 78 Mul, 21 Concat, 16 Add, 10 Split, 3 MaxPool, 2 MatMul, 2 Softmax, 2 Resize | Verified |
| Stored tensors | 9,423,729 initializer elements; 37,695,060 raw initializer bytes; includes integer shape/constants | Verified; not all are learned parameters |
| Weight/bias inventory | 9,413,187 elements in tensors ending in `weight` or `bias` | Verified; exported/fused inventory, not unfused training parameter count |
| NMS | No ONNX NonMaxSuppression node; NumPy NMS runs on CPU | Verified |
| Training image count | 100,000+ claimed by owner/name; dataset not included | Unknown: not independently verified and not an inference sizing variable |

### Why Small, rather than Nano

The first two convolution weights are `[32,3,3,3]` and `[64,32,3,3]`. Ultralytics' YOLO11 configuration uses base opening widths 64 and 128, with width scaling 0.50 for Small and 0.25 for Nano. The observed 32/64 widths match Small; Nano would begin at 16/32. Subsequent blocks include C3k2-style paths, the SPPF max-pool sequence, attention operations consistent with C2PSA, multiscale resize/concatenation, and a Detect head. The approximately 9.4 million stored weight elements are consistent with Small, rather than the approximately 2.6 million parameter standard Nano. An exported single-class/fused model need not exactly match an 80-class unfused parameter total. ONNX node count is also not the original training module/layer count. [Official YOLO11 architecture configuration](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/cfg/models/11/yolo11.yaml).

The output has 40² + 20² + 10² = 2,100 predictions at strides 8, 16, and 32. The engine explicitly rejects different input/output shapes; a replacement must satisfy that contract or require a separately authorized implementation change.

### Computational scale

**Verified static calculation:** ONNX shape inference resolves every Conv output. Summing output elements × input channels per group × kernel area gives **2,662,124,800 convolution MACs per image**, or about **5.324 GFLOPs** if one MAC counts as two operations. This excludes attention MatMul, activations, resizing, decoding, and all host work; it is not a complete model FLOP measurement or a timing prediction.

**Estimated comparison:** Ultralytics lists standard 640-pixel YOLO11n at 6.5 GFLOPs and YOLO11s at 21.6 GFLOPs. Quarter-area scaling suggests roughly 1.6 and 5.4 GFLOPs at 320, respectively, but attention and fixed overhead do not all scale linearly. Nano should reduce work materially; no fixed FPS multiplier follows. [Official YOLO11 model metrics](https://docs.ultralytics.com/models/yolo11/).

320 inference uses one quarter of the pixels of 640, but capture remains full-window resolution. At 1920 × 1080, letterboxing reduces the image to 320 × 180 within a 320 square, so distant targets may lose detail. Training dataset size affects learned quality, not the per-frame architecture's resource requirements.

## 3. Free AI hardware requirements

There are two distinct configurations: **current YOLO11s** and **planned YOLO11n**. Saved Small timings cannot be advertised as Nano results.

### Execution requirements

- **Technically Supported:** Windows capture, Python-native dependencies, and the current environment target Windows x64. Python 3.10.5 is the inspected environment; this is not a claim that every other Python version fails.
- **Technically Supported:** ONNX Runtime DirectML prefers a usable DirectX 12 adapter, then includes CPUExecutionProvider. CUDA, TensorRT, ROCm, and OpenVINO are not selected by this code. RTX hardware is unnecessary to expose the implemented GPU path.
- **Technically Supported:** CPU execution is feasible for this graph. CPU-only here means neural inference on CPU; normal display/capture graphics requirements remain. Actual CPU-only FPS and gameplay contention are Unknown.
- **Unknown:** Lowest CPU generation/core count, RAM capacity, dedicated VRAM capacity, and sustained game-plus-AI performance. None are established by the graph fitting in a 36 MiB file.

### Provisional low-end test targets, not published minimums

| Test tier | Configuration to test | Status and rationale |
|---|---|---|
| Accessible starting candidate | GTX 1050 Ti 4 GB or GTX 1650 4 GB; Core i5-8400 or Ryzen 5 2600; 16 GB dual-channel RAM | Estimated: useful below-1660-Ti candidates for both actual Small and future Nano; not verified equivalents or guarantees |
| Lower boundary exploration | GTX 1050 2 GB; RX 560 4 GB; Core i5-6500; 8 GB versus 16 GB | Estimated: deliberately stress VRAM, older CPU, and paging; avoid declaring failure solely from GPU naming |
| Integrated alternative | Ryzen 5 5600G Vega graphics; Intel Iris Xe with dual-channel RAM; 16 GB then 32 GB | Estimated: shared-memory alternatives; local gaming competes for bandwidth/power |
| Recommended validation candidate | GTX 1660 SUPER 6 GB or RX 6600 8 GB; Core i5-12400 or Ryzen 5 5600; 16–32 GB | Estimated: validation starting points only; no measured recommendation exists |

These are experiments to locate a boundary, not purchase recommendations. No numeric detection FPS, latency, or game loss is asserted for them. The lowest usable PC is **Unknown** until a candidate meets the joint acceptance criteria in section 9. A 2 GB card may fit inference yet fail under game VRAM pressure; a stronger card at 100% game load may also have poor detection latency.

For planning only, 16 GB is a sensible first system-memory test capacity and 32 GB a multitasking comparison. Neither is an established app minimum. Test 8 GB explicitly rather than excluding accessible machines without evidence. A dedicated GPU is optional for the execution path, but real-time usefulness on CPU/iGPU remains conditional.

## 4. Premium YOLO26 audit and provisional requirements

**Verified inventory:** No YOLO26 `.onnx`, `.pt`, `.pth`, engine, or model configuration exists in the project outside dependency files. The handoff ZIP contains documentation only. No premium selection code exists in the inspected pipeline. Exact premium variant, precision, class count, input size, and export mode are **Unknown**.

**Technically Supported at upstream framework level:** Ultralytics documents YOLO26 n/s/m/l/x, ONNX export, DFL-free regression, and both conventional and NMS-free detection heads. A conventional one-class 320 export might preserve the current shape contract; this must be inspected and tested. The NMS-free output documented as `[N,300,6]` fails today's `[1,5,2100]` check and requires a new decoder. ONNX export support alone does not establish DirectML operator coverage or application integration. [Official YOLO26 documentation](https://docs.ultralytics.com/models/yolo26/).

| Premium scenario | Provisional resource interpretation | Status |
|---|---|---|
| YOLO26n, FP32, one class, 320 | Start with the same accessible candidates as intended YOLO11n; not automatically a higher hardware tier | Estimated |
| YOLO26s, FP32, one class, 320 | Start with actual YOLO11s test candidates; head choice may change overhead | Estimated |
| Larger variant, 640+, segmentation/pose | Separate resource and decoder qualification needed; no premium SKU assumed | Unknown |

For context only, upstream **640-pixel, COCO, fused-model** tables list YOLO26n at 2.4M parameters/5.5 GFLOPs and YOLO26s at 9.5M/20.9 GFLOPs. Their CPU ONNX entries are 38.9/87.2 ms and T4 TensorRT entries 1.7/2.5 ms. These are **external reference measurements**, not PrecisionAI results, not DirectML results, and not 320-pixel forecasts. The simplified head can improve efficiency; changing generation does not justify assuming higher minimums. [YOLO26 performance table and measurement notes](https://docs.ultralytics.com/models/yolo26/#performance-metrics).

Premium minimum/recommended GPU, CPU, RAM, VRAM, AI FPS, and latency remain **Unknown**. Provisionally reuse the free test matrix only under the stated n/s-at-320 assumptions. Do not publish premium hardware promises until the exact export is integrated and measured.

## 5. GPU compatibility matrix

The runtime requires a DirectX 12-capable device and functioning driver. Upstream gives historical examples starting at NVIDIA Kepler, AMD GCN, and Intel Haswell graphics; these are API reach, not PrecisionAI performance endorsements. Exact device, driver, OS, model operators, and session creation still need validation. The source correctly disables memory patterns and selects sequential execution for DirectML. It does not explicitly select an adapter, which matters on hybrid laptops. [ONNX Runtime DirectML requirements and configuration](https://onnxruntime.ai/docs/execution-providers/DirectML-ExecutionProvider.html).

| GPU category | Execution compatibility | PrecisionAI game-plus-AI qualification | Main caveats |
|---|---|---|---|
| NVIDIA GTX | Technically Supported for suitable DX12 devices/drivers | Unknown for named cards | Older/mobile variants, VRAM pressure, driver availability; GTX does not imply rejection |
| NVIDIA RTX | Technically Supported for suitable DX12 devices/drivers | Unknown for named cards | No CUDA/TensorRT path or guaranteed Tensor Core benefit in this implementation |
| AMD Radeon discrete | Technically Supported for suitable DX12 devices/drivers | Unknown for named cards | DirectML path, not ROCm; operator/driver and game contention tests required |
| Intel Arc | Technically Supported subject to successful DX12/DirectML checks | Unknown | Adapter selection, driver, transfer and scheduling behavior |
| Intel integrated | Technically Supported on qualifying devices | Unknown | Shared RAM/bandwidth, power, old driver/API coverage; no universal Intel guarantee |
| AMD integrated | Technically Supported on qualifying DX12 devices | Unknown | Shared RAM and bandwidth; test memory channels, reserved/shared memory, local game load |
| Older/non-DX12 or broken driver | GPU acceleration unavailable; CPU inference path may remain possible | Unknown until CPU test | Do not call the whole system below minimum merely because DML fails if a qualified CPU mode exists |

No named GPU has a reproducible passing hardware record in this repository. Historical profiles establish DirectML execution on an **unidentified** adapter, not broad brand validation. Drivers should be vendor-supported for the exact adapter and OS; no defensible universal minimum driver version is recorded. VRAM capacity is not a performance rating, and iGPU shared-memory capacity must not be treated as dedicated VRAM.

### OS and runtime detail

**Technically Supported API floor:** Windows 10 version 1903/build 18362 introduces both the relevant DirectML baseline and HWND-based capture interop. This is not a validated minimum for the entire installed dependency set. **Estimated release target:** a currently supported Windows 11 x64 release; validate exact builds before declaring support. Windows 10 x64 should remain conditional until the complete package is qualified. Linux/macOS are not supported by the current Windows capture/input implementation. Windows ARM64 and 32-bit deployment are unqualified. [Microsoft HWND capture API requirements](https://learn.microsoft.com/en-us/windows/win32/api/windows.graphics.capture.interop/nf-windows-graphics-capture-interop-igraphicscaptureiteminterop-createforwindow).

Inspected environment: Python 3.10.5; onnxruntime-directml 1.23.0; windows-capture 2.0.1; numpy 2.2.6; opencv-python 5.0.0.93; Pillow 12.3.0; pywin32 312; vgamepad 0.2.0; onnx 1.23.2. These are **Verified installed versions**, not a tested support range or lockfile. ONNX tooling is an audit dependency; runtime inference loads through ORT. No release installer or dependency manifest was found.

ONNX Runtime Windows builds require the Visual C++ runtime described in its installation guide. Validate the appropriate x64 redistributable and native DLL loading during packaging. No separate CUDA toolkit is required for this DirectML route. DirectX 12 driver/runtime support is distinct from a game's selected DirectX rendering mode. [Official ONNX Runtime installation requirements](https://onnxruntime.ai/docs/install/).

### Additional physical hardware

**Technically Supported:** No capture card, second PC, external AI accelerator, DMA device, microcontroller, or physical controller is required by capture/inference code. Keyboard/mouse/controller choices are peripherals, not neural-inference requirements. SendInput uses Windows APIs; ViGEm is a virtual-controller software/driver route. `input_manager.py` imports vgamepad unconditionally, and its installed backend connects to ViGEmBus during import: driver availability can therefore affect even a caller intending to select SendInput. This is a dependency issue, not a requirement to buy controller hardware. The live pipeline does not import InputManager or connect detections to input actions.

## 6. Full-pipeline performance and memory analysis

### Timing definitions

- **Game FPS:** locally rendered/presented game frames per second. In GeForce NOW, distinguish remote game rendering from local stream presentation/decode.
- **Capture FPS:** native callbacks accepted into the latest-frame buffer per elapsed second; update-on-change behavior means this need not equal display refresh.
- **AI FPS:** unique frames completing the inference pipeline per elapsed second. Skipped sequences are expected with a latest-frame buffer.
- **Model latency:** time around `session.run`, including execution/provider transfer/synchronization work covered by that call.
- **Pipeline processing latency:** preprocessing + session.run + decode/NMS. `LivePipeline.inference_ms` measures this combined work despite its name.
- **Detection age:** capture receipt to result publication/consumption. True screen-to-overlay latency additionally includes acquisition, scheduling, rendering/presentation and display delays.

These metrics are not interchangeable. `1000 / one_model_run_ms` is not sustained AI FPS. Counts of 674 processed frames or sequence 715 without a recorded matching start/end interval cannot establish throughput. A diagnostic script's configured duration does not prove the saved artifact's measurement window.

### Existing measured evidence

| Artifact | Actual observation | Permitted conclusion |
|---|---|---|
| `test_artifacts/capture_test_20261113_055846/capture_test_results.json` | 1920 × 1080 BGRA GeForce NOW Fortnite frame; 7.8549 ms single model run; one detection at .10/.25 | Verified historical single-frame detection/model timing; no hardware attribution |
| `test_artifacts/capture_test_20261113_060411/capture_test_results.json` | Same capture category; 7.4398 ms single run; two detections at both thresholds; 674 processed frames, sequence 715 | Verified historical observations; no sustained FPS or game-loss conclusion |
| `onnxruntime_profile__2026-11-12_21-33-57.json` | One DirectML fused-node event; model_run duration 13.760 ms | Verified historical ORT event, not steady-state distribution |
| `phiai_stage_a_profile_2026-11-13_01-14-18.json` | One DirectML fused-node event; model_run 25.378 ms | Verified historical event; initialization/warmup conditions not established |
| `phiai_stage_a_profile_2026-11-13_01-15-05.json` | One DirectML fused-node event; model_run 22.683 ms | Verified historical event; not an average or comparable benchmark series |
| Development-status handoff | Reports 10 synthetic/mocked tests passed in 0.114 s and one Roblox capture/mapping smoke test | Historical documentation only; no saved console record; not performance qualification |

Profile durations were converted from microseconds to milliseconds. The differences between these events and selected-frame JSON timings reinforce the need for warmup and distributions; do not choose only the fastest number. CPU provider listing does not demonstrate CPU-only performance. No per-stage preprocessing/postprocessing timings, CPU/GPU utilization, peak RAM/VRAM, overlay rendering timings, game frame-time comparison, or hardware inventory accompanies these records.

### Source-derived overhead

1. **Capture — Technically Supported analysis:** Windows Graphics Capture delivers a full-window BGRA buffer. Each active callback copies it into owned NumPy memory and queries window geometry before publishing. Focus loss/minimization causes callback rejection, and inference pauses. A single latest slot avoids unbounded queue latency but does not eliminate native capture work or transient overlapping frames.
2. **Preprocessing — Technically Supported analysis:** Full-resolution cv2 BGRA/BGR-to-RGB conversion, Pillow bilinear resize, 114-valued letterbox, float32 normalization, HWC-to-NCHW transpose and contiguous copy run on the host. There is no GPU preprocessing or capture-to-inference zero-copy binding. Memory traffic and CPU time grow with capture resolution even though neural input stays fixed.
3. **Inference — Technically Supported analysis:** One worker/session processes batch one. DirectML is preferred, CPU is also registered. No explicit thread budget, AI FPS cap, precision conversion, quantization, or multi-adapter selection is implemented. The 2 ms poll interval is an idle/duplicate wait, not a 500-FPS promise or a fixed sleep after each inference. Provider presence alone does not prove all operators execute on GPU.
4. **Postprocessing — Technically Supported analysis:** Up to 2,100 candidates are checked/filtered on CPU. NumPy greedy NMS iterates over remaining boxes; worst-case work approaches quadratic in surviving candidates. Low confidence thresholds and busy frames can increase latency. Saved one/two-box examples do not bound worst-case NMS cost.
5. **Visualization — Verified implementation scope:** Data copying, geometry validation and coordinate translation exist. There is no transparent overlay, renderer, full desktop UI, or cloud panel. Their resource costs are Unknown, not zero in a future release. Stale-data rejection at a default 0.5 seconds is a correctness guard, not an acceptable real-time latency claim.
6. **Multiple components — Estimated risk:** Diagnostic scripts can create additional sessions; separate application processes each carry native libraries, model allocations and buffers. Preview copying, Discord/browser, stream decode, future UI, and local gameplay must be included in the final release benchmark.

### Memory accounting: calculable buffers versus unknown process demand

| Allocation | Analytic size | Status |
|---|---|---|
| One BGRA frame at 1280 × 720 | 3.52 MiB | Technically Supported calculation |
| One BGRA frame at 1920 × 1080 | 7.91 MiB | Technically Supported calculation |
| One BGRA frame at 2560 × 1440 | 14.06 MiB | Technically Supported calculation |
| One BGRA frame at 3840 × 2160 | 31.64 MiB | Technically Supported calculation |
| Full-size RGB conversion at 1080p | 5.93 MiB | Technically Supported calculation |
| FP32 input tensor | 1,228,800 bytes, approximately 1.17 MiB | Verified dimensions; analytic storage |
| FP32 output tensor | 42,000 bytes, approximately 41.0 KiB | Verified dimensions; analytic storage |
| Initializer raw data | Approximately 35.95 MiB | Verified file tensor data; not total resident weights/VRAM |
| Process working set/commit and peak dedicated/shared GPU memory | Not measured | Unknown |
| Total system memory during local gameplay | Not measured | Unknown |

Native capture surfaces, CPU copies retained while the next callback arrives, Pillow/intermediate arrays, ORT activation tensors, compiled graphs, allocator caching, driver allocations and game assets add to these sizes. CPU and GPU representations may coexist. Do not add only weights + input/output and call that minimum VRAM. Integrated GPUs share system RAM; dual-channel bandwidth and reserved/shared-memory policies matter.

Game resolution raises game workload, capture copy traffic and host preprocessing. Moving from 1080p to 4K quadruples frame pixel count while model input stays 320. It does not imply quadrupled complete inference time. GPU utilization, power limits, CPU contention, and scheduling can increase latency nonlinearly. No percentage in-game FPS loss is established for any resolution or game.

## 7. Official requirements comparison table

This table is safe to publish **only with the labels and qualifications retained**. Free refers to intended YOLO11n; the currently integrated YOLO11s has not qualified a hardware minimum either. Premium assumes no chosen variant. Candidate specifications in section 3 are intentionally not promoted into established requirements.

| Component | Free Minimum | Free Recommended | Premium Minimum | Premium Recommended |
|---|---|---|---|---|
| GPU | Technically Supported: qualifying DX12 adapter for DML; CPU inference alternative. Lowest usable GPU Unknown | Unknown: no validated recommendation | Unknown: model absent; qualifying DX12 is a provisional execution route | Unknown: variant and tests required |
| CPU | Technically Supported: x64 processor matching native runtime; lowest usable model Unknown | Unknown; estimated first test target i5-12400/Ryzen 5 5600 | Unknown; provisional x64 runtime target | Unknown; n/s-at-320 can start with free candidates |
| RAM | Unknown; Estimated test capacities 8 and 16 GB | Estimated planning target 16–32 GB; unverified | Unknown; Estimated 16 GB test start for n/s-at-320 | Unknown; Estimated 16–32 GB test comparison |
| VRAM | Unknown dedicated minimum; shared-memory path Technically Supported | Unknown; Estimated 4–8 GB candidate capacities, not app allocation claims | Unknown; shared-memory possibility conditional on export | Unknown; benchmark exact export and game |
| Operating System | Technically Supported: Windows x64; underlying APIs begin at Windows 10 1903, complete stack floor unverified | Estimated release target: supported Windows 11 x64, qualification pending | Estimated: same Windows x64 route after integration | Estimated: supported Windows 11 x64, qualification pending |
| GPU Acceleration | Technically Supported: ONNX Runtime DirectML; Verified historical DML events for actual Small on unidentified adapter | Technically Supported: DirectML; recommended adapter Unknown | Technically Supported upstream ONNX export; app integration Unknown | Unknown until exact export/adapter qualification |
| Expected AI FPS | Unknown for intended Nano and all hardware tiers | Unknown | Unknown | Unknown |
| Expected Latency | Unknown; actual Small historical 7.4398/7.8549 ms model-only samples are not a Nano or end-to-end promise | Unknown | Unknown | Unknown |

No hardware row represents a Verified game-plus-AI performance minimum. That absence is the central audit result, not permission to fill gaps with competitor specifications.

## 8. Hardware compatibility checker specification

### Inputs and evidence

Retain the requested GPU, CPU, RAM, OS, game, and desired AI version. Also request or detect GPU PCI vendor/device/subsystem IDs, desktop versus laptop model, all adapters, active inference adapter, dedicated VRAM, shared memory, driver version, OS build/architecture, RAM channels where available, game resolution/settings/render API/FPS cap, local versus streamed game, model SHA-256, app/runtime versions, power mode, and whether preview/overlay is enabled. Missing critical fields must remain explicit.

A web form cannot reliably validate DirectML, actual VRAM budget, WGC permissions, or inference speed from a typed GPU name. Offer a future local diagnostic that produces a versioned result record. Avoid relying solely on browser renderer strings, GPU numbering, or Windows' reported aggregate graphics memory. CPU name alone also cannot capture laptop power/thermal behavior.

### Validation stages

1. Match input names to hardware IDs where possible; distinguish similarly named desktop/mobile cards and memory variants. Report unresolved identity as Not Yet Tested.
2. Check OS architecture/build and native dependency loading. Test HWND capture of the intended game/window, including focus, resizing, mixed DPI, and borderless modes. A supported runtime does not establish game capture support.
3. Enumerate DXGI adapters, reject software adapters for hardware acceleration claims, inspect dedicated/shared capacities and current memory budget, and attempt D3D12/DirectML device creation. A DX12 marketing label is insufficient.
4. Load the **exact released model** using the shipped runtime and selected adapter. Confirm input/output contract, finite/correct outputs, operator placement and unexpected CPU fallback using diagnostics/profiling. Provider registration alone does not pass this gate. Current code has no explicit adapter control; diagnostics should report the adapter actually used and flag ambiguity.
5. Measure warm and cold startup, repeated inference, full capture pipeline, live memory peak, thermal stability and game impact. Require the accepted profile's resolution/settings/components. Qualify CPU-only separately rather than passing a silent CPU fallback as GPU acceleration.
6. Compare against a versioned results registry keyed by model hash, app/runtime version, hardware/driver/OS, game/configuration and test protocol. Do not transfer Small results to Nano or YOLO26, nor stream results to local-game tests.

### Status definitions and precedence

| Status | Rule |
|---|---|
| Below Minimum | A known, established hard requirement fails for every permitted route, or a qualified performance minimum fails under matching conditions. Record the reason. Unsupported current Windows platform can be rejected from source; DML failure alone is not universal failure when CPU mode is permitted. |
| Not Yet Tested | Critical details missing, model unavailable/unintegrated, adapter ambiguity, incompatible output contract, or no applicable qualified record. This is today's default for performance claims, including premium. |
| Minimum Requirements Met | Complete input record satisfies a published, evidence-backed minimum profile; label whether based on a matching qualified configuration rather than a fresh local measurement. No such performance profile exists yet. |
| Compatible | The local diagnostic or an exact matching verified registry configuration passes the joint game-plus-AI protocol. Scope the result to the tested mode; this is not a universal claim across games/settings. |
| Recommended | A passing verified configuration additionally meets the published higher target and resource headroom criteria. None established yet. |

For one primary label: confirmed hard failure takes precedence; otherwise critical uncertainty produces Not Yet Tested; otherwise Recommended, then Compatible, then Minimum Requirements Met. Show technical execution support and evidence confidence as separate fields. Do not label an untested faster-numbered GPU Recommended by ranking alone. A GPU missing from the registry is not Below Minimum merely because it is unfamiliar.

## 9. Required benchmark tests

### Proposed acceptance targets, not measured capabilities

Choose product targets before assigning hardware tiers. **Estimated policy proposal:** minimum usable mode sustains at least 30 completed unique AI frames/s, capture-receipt-to-result p95 at most 50 ms, and no more than 10% degradation in both average game FPS and 1% low FPS. Recommended target: at least 60 AI FPS, p95 at most 25 ms, and no more than 5% degradation. Evaluate crowded-frame detection quality as well; fast empty-frame processing does not establish usefulness. These thresholds are proposed product policy, not facts inferred from existing tests. If the game/capture source delivers fewer frames than the selected target, report the target as unassessable under that profile and test an appropriate lower-rate mode separately.

### Protocol

1. Freeze actual Small hash, intended trained Nano export, and selected YOLO26 export separately. Record variant, precision, resolution, class count, output mode, opset and thresholds. Validate output correctness on representative labeled frames, including distant enemies. Premium NMS-free integration must be completed before comparing it.
2. Record exact hardware, VRAM, RAM capacity/channel layout, driver, Windows build, Python/native package versions, power plan, laptop charger state, temperatures and clocks. Do not infer historical hardware from the audit machine today.
3. Measure game-only baseline, capture-only, inference on stored frames, capture plus AI, and final UI/overlay/preview plus AI. Include Discord/browser and streamed-game decode as distinct workload profiles. Run local Fortnite and at least one additional supported target; keep cloud streaming separate.
4. Use deterministic/repeatable gameplay routes or replays, paired randomized-order baseline/AI runs, at least three repetitions, 30 seconds warmup then five minutes measured per case, plus a 30-minute thermal/memory soak on boundary candidates. Also report cold model startup separately. Do not discard meaningful stutters as warmup without documentation.
5. Capture 720p/1080p/1440p and selected 4K cases, windowed/borderless and capture-permitted fullscreen modes. Test capped game FPS leaving headroom versus uncapped GPU saturation. Test 60/120/144 Hz presentation where applicable, focus loss, minimize, resizing, multi-monitor/mixed DPI and hybrid GPU selection.
6. Force and record CPU-only versus DML mode in a separate diagnostic harness, with no application-file changes during this audit. Probe exact-model operator placement, output parity, and load failure behavior. Test one session versus two processes/sessions to identify multiplier costs.
7. Record per-frame preprocess, ORT call, decode/NMS, receipt-to-result and result-to-consumer timing; report p50/p95/p99/max, not just means. Record unique capture/processed counters over the same measured interval, dropped/skipped frames, inactive time and source frame availability. Receipt timestamp follows the callback copy, so measure earlier acquisition/copy work separately; native source timestamps require clock-domain calibration.
8. Log game frame times/average and 1% lows, process CPU time and per-core load, GPU compute/3D/copy engines, working set/private commit/peak, dedicated/shared GPU usage and budget, paging, temperatures and power. Whole-GPU usage cannot be attributed entirely to PrecisionAI. Use paired baselines to quantify incremental resource cost.
9. Verify stability and detection accuracy under representative dense scenes and confidence thresholds .10/.25. NMS time is scene-dependent. For true visible detection latency, use synchronized presentation instrumentation or external high-speed observation; capture-receipt age alone is not screen-to-overlay latency.
10. Save raw timestamped results, hardware manifest, model hashes, settings, repeated-run summary and pass/fail reasons. Only then publish a minimum/recommended profile and populate the checker registry. Requalify meaningful model/runtime/renderer changes.

### Hardware coverage priority

First test the section 3 candidates below GTX 1660 Ti; then GTX 1660 Ti/SUPER, RTX 2060/3060, RX 580/RX 6600, Intel Arc A380/A580, Intel UHD/Iris Xe, and AMD Vega/RDNA integrated devices available to the team. These are **Estimated test selections**, not compatibility endorsements. Pair older four-core CPUs and newer six-core CPUs with 8/16/32 GB configurations. Include at least one shared-memory laptop and one dual-adapter laptop. A passing desktop GPU record does not qualify the similarly named mobile part.

The lowest reasonable launch configuration is the weakest **actually passing full configuration**, not the oldest DirectML API example. Until those tests are complete, “Not Yet Tested” is the accurate result.

## 10. Public-facing wording

### Website / Discord copy safe to use now

> **PrecisionAI system requirements are being validated.** The current development model is YOLO11s at 320 × 320; the planned free flagship is YOLO11n. The premium YOLO26 model is not yet integrated.
>
> **Technically Supported:** The current software targets Windows x64 and uses ONNX Runtime DirectML on suitable DirectX 12 graphics devices, with a CPU inference path. NVIDIA, AMD and Intel devices may qualify, including some integrated graphics. Exact device, driver and game tests are required.
>
> **Unknown:** Verified minimum/recommended GPU, CPU, RAM and VRAM capacities, sustained AI FPS, end-to-end latency and local-game FPS impact have not yet been established. A dedicated GPU is not required by the inference code, but usable gameplay performance on CPU or integrated graphics is not yet verified.
>
> No external AI device or capture card is required. Hardware without an applicable benchmark record will be marked **Not Yet Tested**. GPU model names alone do not guarantee compatibility.

Do not advertise “GTX 1660 Ti minimum,” “all GPUs supported,” “120+ AI FPS,” “under 8 ms end-to-end,” or a heavier premium requirement based on the current evidence. The selected-frame timings do not support those statements.

## Evidence index and audit limitations

Primary local evidence: `inference_engine.py` (model contract/provider setup/preprocess/decode), `capture_engine.py` (WGC and owned latest-frame buffer), `live_pipeline.py` (single worker and timing scope), `input_manager.py` (Windows SendInput/ViGEm backends), `window_geometry.py`, `visualization_data.py`, `VISUALIZATION_PIPELINE.md`, `tests/test_visualization_pipeline.py`, `stage_a_audit.py`, capture/preprocessing/threshold diagnostic scripts, all three root ORT profiles, both saved JSON capture reports, and the handoff architecture/status/file-map documents and ZIP inventory. Image artifacts support example capture/detection provenance but do not encode a resource benchmark or ground-truth accuracy evaluation.

The existing `stage_a_audit.py` was inspected rather than executed because it enables profiling and writes new artifacts. Existing diagnostic capture scripts also write images, open native capture, or execute top-level actions and were not run. This audit's ONNX checker/shape calculations do not load input automation or perform gameplay. Installed package versions were read using distribution metadata. No dependencies were reinstalled.

External sources were consulted on the audit date. Upstream documentation can change and reports standard pretrained models, not the custom PrecisionAI export. Keep those references separate from local verification. This report deliberately leaves Unknown cells where the project lacks evidence; replacing them with estimated SKU minimums would undermine a public compatibility checker.

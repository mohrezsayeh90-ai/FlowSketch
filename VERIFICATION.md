# FlowSketch production verification

The public site runs on GitHub Pages with `main` and `/(root)` as its source. GitHub enforces HTTPS. An unauthenticated request returned the public HTML, and the HTTP address redirected to the canonical HTTPS page.

The deployed HTML matched the original `FlowSketch_v21.html` byte for byte. It contains the trained model data, WebAssembly, Blob worker sources, a font, artwork, and analytical and archived FEM benchmark data. The SHA-256 digest is `3a4730585f00bbc875987e7298d324449a9e6aab1023e2617aaa48cfcf196829`.

[Application](https://mohrezsayeh90-ai.github.io/FlowSketch/) · [Verification run](https://github.com/mohrezsayeh90-ai/FlowSketch/actions/runs/50302204052)

## Production browser coverage

The checks ran in Playwright on GitHub’s Linux runners against the public HTTPS page.

| Browser | Coverage | Result |
| --- | --- | --- |
| Chromium 159.0.8154.0 | Full set below, including touch emulation at 390 × 844 and 820 × 1180 | 18 passed |
| Firefox 153.0 | Straight and constricted channel inference, plus velocity and pressure views | 3 passed |
| WebKit 26.5 | Straight and constricted channel inference, plus velocity and pressure views | 3 passed |

| Feature | Observation on Chromium |
| --- | --- |
| Geometry and model | Drew a channel and a custom wall with pointer input. Solved straight, constricted, and drawn channels. Ran the experimental skewed inlet profile and downloaded it as CSV. |
| Field visualization | Rendered speed, axial and transverse velocities, pressure, and 13 streamlines. |
| Particle transport | Released and tracked a particle, moved the magnet and ran gradient-force steering, launched a spring pair, and exported 123 Inertia Atlas routes. |
| FEM and benchmarking | Ran browser FEM comparison and downloaded 6,885 grid rows. Recomputed the Re 10 analytical plane Poiseuille and Re 30 archived symmetric constriction benchmarks. |
| Case Study Lab | Opened the lab, verified the chart rendered, and downloaded the case CSV. |
| Downloads | Verified flow-field, FEM, case, inlet, spring and Atlas CSV files and a PNG snapshot. |
| Touch layouts | Used touch controls to load a straight channel and switch to pressure on both emulated viewports. The canvas fit the viewport in each test. |

## Numerical consistency

Chromium evaluated the straight channel, constriction, drawn wall, and variable-inlet profile on both localhost and the deployed site. Every case compared 20,655 velocity and pressure values on a 153 × 45 grid. The maximum absolute difference was zero in all four cases. The fitted geometry and sampled walls also matched, and the field, FEM and Case Study Lab CSV exports were byte-identical.

The Firefox and WebKit core runs returned the same sampled walls and field values as the Chromium reference in both cases. Firefox’s fitted control values differed from Chromium’s for the constriction case.

## Runtime observations and limits

- No application JavaScript exceptions, WebAssembly failures, or worker initialization errors were observed. Chromium reported one HTTP 404 for the browser’s automatic request for the domain-root favicon. It did not affect the application.
- On the test runner, the two default DeepONet workflows on the public page took about 2.1 to 2.4 seconds each as measured from browser interaction to the verified result. The FEM comparison and export check took about 3.8 seconds. These single-run automation times include UI interaction and waiting.
- Chromium’s main JavaScript heap used approximately 7.6 MB at the end of the run. This measurement excludes worker heaps and other browser memory. Long-running memory behavior and performance on low-memory devices were not measured.
- Physical phones and tablets, Safari and Edge products, the remaining benchmark cases, and exhaustive parameter sweeps were outside the test coverage. The app includes particle launch, tracking and grouping. A separate physical particle-formation solver was not identified.

## Sharing assets

The static QR was decoded independently from the 1312 × 1312 PNG, the vector SVG rendered to a raster for scanning, and the 1800 × 1020 sharing card. Each decoded to the public HTTPS application URL.

[QR PNG](sharing/FlowSketch-QR.png) · [QR SVG](sharing/FlowSketch-QR.svg) · [Academic sharing card](sharing/FlowSketch-Sharing-Card.png)

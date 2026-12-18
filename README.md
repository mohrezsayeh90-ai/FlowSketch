# FlowSketch

**Mohammad Reza Sayah**  
**Sharif University of Technology**

FlowSketch is a browser-based research application developed for a master's thesis on neural-operator modeling of two-dimensional microchannel flow and particle transport. It lets researchers draw channel walls, evaluate a trained DeepONet at a selected Reynolds number, and use the predicted flow field to explore transport and compare results with reference solutions.

## Web application

Open [FlowSketch on GitHub Pages](https://mohrezsayeh90-ai.github.io/FlowSketch/).

[QR PNG](sharing/FlowSketch-QR.png) · [QR SVG](sharing/FlowSketch-QR.svg) · [Academic sharing card](sharing/FlowSketch-Sharing-Card.png)

## Capabilities

- Sketch channel walls by hand or start from built-in geometries. Predict velocity and pressure with the embedded wall-geometry DeepONet and inspect field maps, velocity sections, and streamlines.
- Explore tracer and inertial particle trajectories, magnetic steering with the Lorentz and magnetic-gradient force models, and batch particle outcomes with Inertia Atlas and the Target Lab.
- Explore spring-coupled particles and dye advection–diffusion. Use the Flow Observatory to examine flow texture, vorticity, and finite-time Lyapunov exponent fields.
- Compare predictions with an in-browser finite element method (FEM) solve. The benchmark suite includes analytical plane Poiseuille cases and bundled archived FEM samples. Use the Case Study Lab to compare geometries and profiles.
- Evaluate the experimental variable-inlet model for straight channels. Import an inlet profile from CSV or use a built-in profile.
- Save and reopen experiments and export selected fields, profiles, comparisons, and images from the application.

## Run locally

Download the repository or clone it with Git. From its root, start a local static server.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the application on localhost](http://127.0.0.1:8000/). The HTML bundles the application, model parameters, WebAssembly, worker source, artwork, and benchmark data. A local HTTP server provides a consistent origin for browser storage and worker behavior. No build step or backend is required.

## Browser requirements and limitations

- Use a current browser with JavaScript, WebAssembly, Canvas 2D, Blob URLs, and Web Workers enabled. Start with a current desktop Chromium-based browser. Browser policies that restrict inline scripts, WebAssembly, or Blob workers can prevent computation.
- The initial HTML is 16.12 MB before transfer compression. Initial load, FEM solves, and multi-particle workloads depend on the device. Touch layouts are provided, and advanced comparisons are easier to inspect on a larger viewport.
- The wall-geometry model uses fitted channel walls and supports Reynolds numbers from 10 to 100. The experimental inlet model uses straight walls. FEM comparisons and benchmark scores apply to the particular geometry, sampling, and reference used.
- Local experiment storage is browser- and origin-specific. Export experiments and data that you want to retain or move.

On the public site, Chromium 159 passed 18 checks, including touch emulation at 390 × 844 and 820 × 1180. Firefox 153 and WebKit 26.5 passed core checks for inference and velocity and pressure visualization. The report lists the tested workflows and remaining compatibility limits. [Production verification report](VERIFICATION.md)

## Publish a future version

With GitHub Pages configured to deploy from the root of `main`, keep the same repository name and replace `index.html` with the reviewed release. Keep a separate copy of the input release, run the local checks, then commit and push to `main`. Wait for the Pages deployment to finish and open the same application URL. The QR code remains valid as long as that URL stays the same.

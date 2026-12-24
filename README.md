# CERN_LHC_Atlas-CMS-Dimuon-Reconstruction

[![CI](https://github.com/pandeyapransh911/CERN_LHC_Atlas-CMS-Dimuon-Reconstruction/actions/workflows/ci.yml/badge.svg)](https://github.com/pandeyapransh911/CERN_LHC_Atlas-CMS-Dimuon-Reconstruction/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Data Formats](https://img.shields.io/badge/Formats-ROOT%20%7C%20NanoAOD%20%7C%20Parquet%20%7C%20CSV-009688)
![License](https://img.shields.io/badge/License-MIT-green)

A reproducible, modular high-energy physics (HEP) analysis suite for opposite-sign dimuon ($\mu^+\mu^-$) event selection, relativistic invariant-mass reconstruction, resonance signal-plus-background fitting, systematic calibration scans, and ROOT/NanoAOD ingestion on LHC Open Data workflows[cite: 4, 8, 9].

---

## Table of Contents

1. [Executive Overview](#executive-overview)
2. [Architecture & Dataflow Diagrams](#architecture--dataflow-diagrams)
3. [Interactive 3D Event & Detector Visualizers](#interactive-3d-event--detector-visualizers)
4. [Physics Methodology & Mathematical Formulation](#physics-methodology--mathematical-formulation)
5. [Repository Structure](#repository-structure)
6. [Configuration & Selection Cutflow](#configuration--selection-cutflow)
7. [Installation & Reproducible Execution](#installation--reproducible-execution)
8. [Outputs, Diagnostics & Systematic Sweeps](#outputs-diagnostics--systematic-sweeps)
9. [ROOT / NanoAOD Integration & PyROOT Export](#root--nanoaod-integration--pyroot-export)
10. [Quality Assurance, Git Hygiene & Roadmap](#quality-assurance-git-hygiene--roadmap)

---

## Executive Overview

This repository implements an end-to-end dimuon analysis pipeline engineered for clarity, deterministic verification, and publication-grade diagnostics:

* **Multi-format ingestion (`src/io.py`):** Loads CSV, Parquet, and ROOT `TTree`/NanoAOD inputs via `uproot` and `awkward` with explicit branch validation.
* **Relativistic kinematics (`src/kinematics.py`):** Converts collider coordinates $(p_T, \eta, \phi, m)$ to four-momenta $(E, p_x, p_y, p_z)$, evaluates exact invariant mass $M_{\mu\mu}$, computes wrap-safe $\Delta R$, and applies multiplicative momentum-scale calibrations.
* **Cutflow accounting (`src/cuts.py`):** Applies sequential $p_T$, $\vert{}\eta\vert{}$, opposite-charge, and relative-isolation requirements while tracking stage-by-stage efficiencies.
* **Statistical inference (`src/statistics.py`):** Performs Poisson-weighted signal-plus-background fits using exponential and power-law continuum models with $\chi^2/\mathrm{ndf}$ diagnostics.
* **Orchestration & systematics (`src/mass_reconstruction.py`, `src/systematics.py`):** Generates deterministic multi-resonance benchmark samples, exports cutflow/systematic tables and plots, and records `outputs/summary_metrics.json`.
* **Native ROOT bridge (`src/pyroot_spectrum.py`):** Fills a `TH1F` histogram and fits a `TF1` profile into a `.root` artifact when PyROOT is available[cite: 4, 8, 9].

---

## Architecture & Dataflow Diagrams

### End-to-End Reconstruction & Systematic Pipeline

```mermaid
flowchart LR
    subgraph Inputs["Event Sources"]
        ROOT["ROOT / NanoAOD\n(uproot + awkward)"]
        PARQ["Parquet / CSV"]
        GEN["Deterministic Benchmark\n(Multi-Resonance)"]
    end

    subgraph Core["src/ Analysis Engine"]
        IO["io.py\nload_events()"]
        SYS["systematics.py\nScale & Bkg Sweep"]
        CUTS["cuts.py\napply_cutflow()"]
        KIN["kinematics.py\ndimuon_invariant_mass()"]
        STAT["statistics.py\nfit_resonance_model()"]
    end

    subgraph Artifacts["outputs/ & Diagnostics"]
        TAB["tables/cutflow.csv\ntables/systematics.csv"]
        FIG["figures/z_boson_fit.png"]
        JSON["summary_metrics.json"]
        ROOTOUT["dimuon_z_fit.root\n(pyroot_spectrum.py)"]
    end

    ROOT --> IO
    PARQ --> IO
    GEN --> CUTS
    IO --> CUTS
    GEN --> SYS
    IO --> SYS

    CUTS --> KIN --> STAT
    SYS --> KIN --> STAT

    CUTS --> TAB
    STAT --> FIG
    STAT --> JSON
    STAT --> TAB
    STAT -. optional .-> ROOTOUT
```

### Momentum-Scale & Background Model Sweep

```mermaid
sequenceDiagram
    autonumber
    participant CFG as config/analysis_z_dimuon.json
    participant RUN as src/systematics.py
    participant KIN as src/kinematics.py
    participant CUT as src/cuts.py
    participant FIT as src/statistics.py
    participant OUT as outputs/tables/systematics.csv

    CFG->>RUN: Load scale shifts & background models
    loop For each scale shift s in [-1.0%, -0.5%, 0%, +0.5%, +1.0%]
        RUN->>KIN: apply_momentum_scale(df, 1 + s)
        KIN->>CUT: apply_cutflow(scaled_df)
        CUT->>KIN: dimuon_invariant_mass(selected)
        loop For each model in [exponential, power_law]
            KIN->>FIT: fit_resonance_model(masses, bkg_model)
            FIT-->>RUN: mean_gev, sigma_gev, chi2_ndf
        end
    end
    RUN->>OUT: Write systematic scan table
```

---

## Interactive 3D Event & Detector Visualizers

GitHub Markdown sanitizes raw `<script>` tags, so native 3D WebGL views cannot execute inline inside `README.md`. Two complementary 3D representations are provided below: a **cylindrical tracker/muon-chamber schematic** and a **drop-in Three.js / Plotly HTML visualizer** you can open locally or host on GitHub Pages.

### 3D Detector & Back-to-Back Dimuon Coordinate Sketch

```text
                        +Z (Beam Axis / LHC Ring)
                                   ^
                                   |        Muon+ (pT1, eta1, phi1)
                                   |       /
                         .---o-----+-----o---.
                     ,-'    /      |      \    '-.
                   ,'      /   [Tracker]   \      '.
                  /       /   |r| <= 2.4    \       \
                 |       v     (Vertex)       v       |
  +Y (Transverse)|   <===+=========*=========+===>    | -X / +X
                 |       ^         ^         ^        |
                  \       \        |        /        /
                   '.      \  [ECAL/HCAL]  /       ,'
                     '-.    \      |      /    ,-'
                         '---o-----+-----o---'
                                   |
                         Muon- (pT2, eta2, phi2, delta_phi ~ pi)
```

### Standalone 3D Dimuon Event Display (`docs/event_display_3d.html`)

Save the snippet below as `docs/event_display_3d.html` and open it in any browser to inspect an interactive 3D barrel/muon-station cylinder with two back-to-back $\mu^+\mu^-$ tracks:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>3D Dimuon Event Display</title>
  <style>
    body { margin: 0; background: #0b0f17; overflow: hidden; font-family: system-ui, sans-serif; }
    #hud { position: fixed; top: 12px; left: 12px; color: #e6edf3; background: rgba(15,23,42,0.8); padding: 10px 14px; border-radius: 8px; font-size: 13px; }
  </style>
</head>
<body>
  <div id="hud"><strong>Z &rarr; &mu;&plus;&mu;&minus; 3D Detector View</strong> &middot; Drag to orbit, scroll to zoom</div>
  <script type="module">
    import * as THREE from "[https://unpkg.com/three@0.169.0/build/three.module.js](https://unpkg.com/three@0.169.0/build/three.module.js)";
    import { OrbitControls } from "[https://unpkg.com/three@0.169.0/examples/jsm/controls/OrbitControls.js](https://unpkg.com/three@0.169.0/examples/jsm/controls/OrbitControls.js)";

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 100);
    camera.position.set(7, 5, 9);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(innerWidth, innerHeight);
    document.body.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    scene.add(new THREE.AmbientLight(0xffffff, 0.9));

    // Cylindrical muon spectrometer shell
    const barrel = new THREE.Mesh(
      new THREE.CylinderGeometry(3.5, 3.5, 9, 36, 1, true),
      new THREE.MeshBasicMaterial({ color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.25 })
    );
    barrel.rotation.x = Math.PI / 2;
    scene.add(barrel);

    // Beamline axis (z)
    scene.add(new THREE.AxesHelper(4.5));

    // Back-to-back muon tracks
    const makeTrack = (dir, color) => {
      const pts = [new THREE.Vector3(0, 0, 0), dir.clone().multiplyScalar(4.6)];
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      return new THREE.Line(geo, new THREE.LineBasicMaterial({ color }));
    };
    scene.add(makeTrack(new THREE.Vector3(0.82, 0.35, 0.45).normalize(), 0xf97316));
    scene.add(makeTrack(new THREE.Vector3(-0.82, -0.35, 0.38).normalize(), 0xa855f7));

    const animate = () => {
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();
  </script>
</body>
</html>
```

For quantitative 3D kinematic scatter plots (e.g., $(p_{T,1}, p_{T,2}, M_{\mu\mu})$) inside Jupyter notebooks, `plotly.graph_objects.Scatter3d` can be layered directly over `data/processed/dimuon_selected.parquet`.

---

## Physics Methodology & Mathematical Formulation

### Four-Momentum Reconstruction
Each muon candidate is parameterized by transverse momentum $p_T$, pseudorapidity $\eta$, azimuthal angle $\phi$, and the PDG muon mass $m_\mu = 0.1056583755\text{ GeV}$:

$$p_x = p_T \cos\phi, \qquad p_y = p_T \sin\phi, \qquad p_z = p_T \sinh\eta, \qquad E = \sqrt{p_x^2 + p_y^2 + p_z^2 + m_\mu^2}$$

The dimuon invariant mass is computed from the Lorentz-invariant four-momentum sum:

$$M_{\mu\mu} = \sqrt{\max\!\Big(0,\; (E_1 + E_2)^2 - \Vert{}\mathbf{p}_1 + \mathbf{p}_2\Vert{}^2\Big)}$$

### Angular Separation & Scale Calibration
Azimuthal wrapping is handled modulo $2\pi$:

$$\Delta\phi = \big((\phi_1 - \phi_2 + \pi) \bmod 2\pi\big) - \pi, \qquad \Delta R = \sqrt{(\eta_1 - \eta_2)^2 + (\Delta\phi)^2}$$

Momentum-scale systematics apply a multiplicative factor $k = 1 + \delta_s$ to both muon transverse momenta prior to cutflow evaluation and mass calculation.

### Signal-plus-Background Models
Binned fits minimize Poisson-approximated $\chi^2$ using $\sigma_i = \max(\sqrt{N_i}, 1)$:

* **Exponential continuum:** $f_{\text{exp}}(m) = S \exp\!\left(-\frac{(m - \mu)^2}{2\sigma^2}\right) + B \exp\!\big(-\lambda (m - m_{\min})\big)$
* **Power-law continuum:** $f_{\text{pow}}(m) = S \exp\!\left(-\frac{(m - \mu)^2}{2\sigma^2}\right) + B \left(\frac{\max(m, 1)}{\max(m_{\min}, 1)}\right)^{-p}$

---

## Repository Structure

```text
CERN_LHC_Atlas-CMS-Dimuon-Reconstruction/
├── config/
│   └── analysis_z_dimuon.json          # Cuts, fit ranges, PDG Z reference, sweep grid
├── src/
│   ├── __init__.py
│   ├── cuts.py                         # Sequential cutflow & efficiency accounting
│   ├── io.py                           # CSV, Parquet, and ROOT/NanoAOD (uproot) loader
│   ├── kinematics.py                   # 4-momenta, M_mumu, delta_R, scale shifts
│   ├── mass_reconstruction.py          # Benchmark generator, fit CLI, plots, metrics
│   ├── pyroot_spectrum.py              # Optional PyROOT TH1F + TF1 exporter
│   └── statistics.py                   # Exponential & power-law S+B curve fits
├── tests/
│   └── test_analysis.py                # Cutflow, wrapping, scale, and fit tests
├── outputs/
│   ├── figures/z_boson_fit.png         # Nominal Z-boson fit diagnostic
│   ├── tables/cutflow.csv              # Stage-by-stage selection counts & efficiencies
│   ├── tables/systematics.csv          # Scale x background model parameter sweep
│   └── summary_metrics.json            # Serialized cutflow & nominal fit summary
├── Makefile                            # setup, test, pipeline, systematics targets
└── pyproject.toml                      # Packaging & dev dependencies (pytest, ruff)
```

---

## Configuration & Selection Cutflow

Default parameters in `config/analysis_z_dimuon.json`:

| Category | Parameter | Nominal Value | Purpose |
| :--- | :--- | :--- | :--- |
| **Dataset** | `record_id` / `tree_name` | `545` / `Events` | CERN Open Data reference metadata |
| **Acceptance** | `min_pt_gev` | `3.0` | Transverse momentum threshold per muon |
| **Acceptance** | `max_abs_eta` | `2.4` | Tracker/muon fiducial pseudorapidity bound |
| **Topology** | `require_opposite_charge` | `true` | Suppresses same-sign charge-misID pairs |
| **Isolation** | `isolation_max_rel` | `0.15` | Relative isolation upper bound |
| **Fit Window** | `z_fit_range_gev` / `z_fit_bins` | `[70.0, 112.0]` / `84` | Z-boson resonance fitting region |
| **Systematics** | `energy_scale_shifts` | `[-0.01, -0.005, 0.0, 0.005, 0.01]` | $\pm 1\%$ momentum calibration sweep |
| **Systematics** | `background_models` | `["exponential", "power_law"]` | Continuum shape comparison |

---

## Installation & Reproducible Execution

```bash
git clone [https://github.com/pandeyapransh911/CERN_LHC_Atlas-CMS-Dimuon-Reconstruction.git](https://github.com/pandeyapransh911/CERN_LHC_Atlas-CMS-Dimuon-Reconstruction.git)
cd CERN_LHC_Atlas-CMS-Dimuon-Reconstruction

python3 -m venv .venv
source .venv/bin/activate

make setup        # Installs package in editable mode + pytest & ruff
make test         # Runs unit and integration tests
make pipeline     # Generates cutflow.csv, z_boson_fit.png, summary_metrics.json
make systematics  # Generates 10-row systematics.csv across scales & backgrounds
```

---

## Outputs, Diagnostics & Systematic Sweeps

* **Nominal benchmark fit:** Earlier local execution on the deterministic multi-resonance sample produced an exponential S+B fit around $\mu \approx 92.48\text{ GeV}$, $\sigma \approx 8.68\text{ GeV}$, and $\chi^2/\mathrm{ndf} \approx 1.03$, written to `outputs/summary_metrics.json` and `outputs/figures/z_boson_fit.png`[cite: 4, 7].
* **Cutflow accounting:** `outputs/tables/cutflow.csv` records raw, $p_T$, $\vert{}\eta\vert{}$, opposite-charge, and isolation event counts.
* **Systematic matrix:** `outputs/tables/systematics.csv` tabulates fitted mean, width, and $\chi^2/\mathrm{ndf}$ across all momentum-scale shifts and continuum models[cite: 4, 7].

---

## ROOT / NanoAOD Integration & PyROOT Export

* **`uproot` + `awkward` ingestion:** `src/io.py` reads `pt1, eta1, phi1, q1, pt2, eta2, phi2, q2` from a specified `TTree` (default `Events`) with optional `max_events` slicing.
* **PyROOT export:** When ROOT/PyROOT is installed in the environment, run:
  ```bash
  python -m src.pyroot_spectrum --input data/processed/dimuon_selected.csv --out-root outputs/dimuon_z_fit.root
  ```

---

## Quality Assurance, Git Hygiene & Roadmap

* **Build metadata hygiene:** Add `*.egg-info/` to `.gitignore` and untrack any committed `*.egg-info/` artifacts if you want a clean source tree[cite: 4].
* **CI workflow restoration:** `.github/workflows/ci.yml` was temporarily deferred during initial push because the token lacked workflow scope; once a token with workflow permissions (or SSH/GitHub CLI auth) is active, restore it and verify green runs on `main`[cite: 8, 9].
* **Planned extensions:** Add $J/\psi$ and $\Upsilon$ simultaneous window fits, pseudo-experiment pull/coverage studies, muon trigger/ID efficiency scale factors, and an automated `ruff check src tests` gate in CI.

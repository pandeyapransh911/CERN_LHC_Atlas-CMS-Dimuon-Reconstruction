from __future__ import annotations
import argparse, json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from src.cuts import SelectionConfig, apply_cutflow
from src.kinematics import dimuon_invariant_mass
from src.statistics import fit_resonance_model

def generate_multi_resonance_sample(n_events: int = 30000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    nz = int(0.30 * n_events)
    nb = n_events - nz
    z_pt = rng.normal(46.0, 8.5, nz).clip(12.0, 140.0)
    z_eta1 = rng.normal(0.0, 1.05, nz)
    z_eta2 = z_eta1 + rng.normal(0.0, 0.30, nz)
    z_phi1 = rng.uniform(-np.pi, np.pi, nz)
    z_phi2 = (z_phi1 + np.pi + rng.normal(0.0, 0.12, nz) + np.pi) % (2 * np.pi) - np.pi
    return pd.DataFrame({
        "pt1": np.concatenate([z_pt, rng.exponential(18.0, nb) + 4.0]),
        "pt2": np.concatenate([z_pt * rng.uniform(0.92, 1.08, nz), rng.exponential(16.0, nb) + 4.0]),
        "eta1": np.concatenate([z_eta1, rng.uniform(-2.3, 2.3, nb)]),
        "eta2": np.concatenate([z_eta2, rng.uniform(-2.3, 2.3, nb)]),
        "phi1": np.concatenate([z_phi1, rng.uniform(-np.pi, np.pi, nb)]),
        "phi2": np.concatenate([z_phi2, rng.uniform(-np.pi, np.pi, nb)]),
        "q1": np.ones(n_events), "q2": -np.ones(n_events),
        "iso1": rng.exponential(0.05, n_events), "iso2": rng.exponential(0.05, n_events),
    })

def run_analysis(config_path: Path, output_dir: Path):
    cfg = json.loads(config_path.read_text())
    sel, cutflow = apply_cutflow(generate_multi_resonance_sample(), SelectionConfig())
    sel["inv_mass_gev"] = dimuon_invariant_mass(sel)
    (output_dir / "tables").mkdir(parents=True, exist_ok=True)
    (output_dir / "figures").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(cutflow).to_csv(output_dir / "tables/cutflow.csv", index=False)
    fit = fit_resonance_model(sel["inv_mass_gev"].to_numpy(), cfg["fitting"]["z_fit_bins"], tuple(cfg["fitting"]["z_fit_range_gev"]))
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.errorbar(fit["centers"], fit["counts"], yerr=fit["errors"], fmt="o", markersize=3, label="Data")
    ax.plot(fit["centers"], fit["pred"], lw=2, label=f"S+B (chi2/ndf={fit['chi2_ndf']:.2f})")
    ax.legend(); fig.tight_layout(); fig.savefig(output_dir / "figures/z_boson_fit.png", dpi=200); plt.close(fig)
    summary = {k: v for k, v in fit.items() if not isinstance(v, np.ndarray)}
    (output_dir / "summary_metrics.json").write_text(json.dumps({"cutflow": cutflow, "fit": summary}, indent=2))
    print(summary)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("config/analysis_z_dimuon.json"))
    p.add_argument("--output-dir", type=Path, default=Path("outputs"))
    a = p.parse_args()
    run_analysis(a.config, a.output_dir)

if __name__ == "__main__":
    main()

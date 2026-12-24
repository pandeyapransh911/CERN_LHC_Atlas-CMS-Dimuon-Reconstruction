from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd
from src.cuts import SelectionConfig, apply_cutflow
from src.kinematics import apply_momentum_scale, dimuon_invariant_mass
from src.mass_reconstruction import generate_multi_resonance_sample
from src.statistics import fit_resonance_model

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("config/analysis_z_dimuon.json"))
    p.add_argument("--output-dir", type=Path, default=Path("outputs"))
    a = p.parse_args()
    cfg = json.loads(a.config.read_text())
    base = generate_multi_resonance_sample()
    rows = []
    for s in cfg["systematics"]["energy_scale_shifts"]:
        sel, _ = apply_cutflow(apply_momentum_scale(base, 1.0 + float(s)), SelectionConfig())
        m = dimuon_invariant_mass(sel)
        for bkg in cfg["systematics"]["background_models"]:
            r = fit_resonance_model(m, cfg["fitting"]["z_fit_bins"], tuple(cfg["fitting"]["z_fit_range_gev"]), bkg)
            rows.append({"scale": s, "bkg": bkg, "mean_gev": r["mean_gev"], "sigma_gev": r["sigma_gev"], "chi2_ndf": r["chi2_ndf"]})
    (a.output_dir / "tables").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(a.output_dir / "tables/systematics.csv", index=False)
    print(f"Wrote {len(rows)} systematic rows.")

if __name__ == "__main__":
    main()

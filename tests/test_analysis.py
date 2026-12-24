import numpy as np
from src.cuts import SelectionConfig, apply_cutflow
from src.kinematics import apply_momentum_scale, delta_r, dimuon_invariant_mass
from src.mass_reconstruction import generate_multi_resonance_sample
from src.statistics import fit_resonance_model

def test_pipeline():
    df = generate_multi_resonance_sample(5000, 11)
    sel, cf = apply_cutflow(df, SelectionConfig())
    assert len(cf) >= 4 and len(sel) > 0
    m = dimuon_invariant_mass(sel)
    assert np.all(np.isfinite(m))
    assert delta_r(np.array([0.0]), np.array([3.14]), np.array([0.0]), np.array([-3.14]))[0] < 0.05
    assert np.median(dimuon_invariant_mass(apply_momentum_scale(df, 1.01))) > np.median(dimuon_invariant_mass(df))
    r = fit_resonance_model(m, 40, (70.0, 112.0))
    assert 85.0 <= r["mean_gev"] <= 97.0

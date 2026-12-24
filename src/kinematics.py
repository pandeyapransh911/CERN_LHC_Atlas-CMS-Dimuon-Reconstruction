from __future__ import annotations
import numpy as np
import pandas as pd

MUON_MASS_GEV = 0.1056583755

def transverse_to_cartesian(pt, eta, phi, mass):
    px, py = pt * np.cos(phi), pt * np.sin(phi)
    pz = pt * np.sinh(eta)
    e = np.sqrt(px**2 + py**2 + pz**2 + mass**2)
    return e, px, py, pz

def apply_momentum_scale(df: pd.DataFrame, scale_factor: float) -> pd.DataFrame:
    out = df.copy()
    out["pt1"] = out["pt1"].to_numpy(dtype=np.float64) * scale_factor
    out["pt2"] = out["pt2"].to_numpy(dtype=np.float64) * scale_factor
    return out

def dimuon_invariant_mass(df: pd.DataFrame) -> np.ndarray:
    m = np.full(len(df), MUON_MASS_GEV, dtype=np.float64)
    e1, px1, py1, pz1 = transverse_to_cartesian(df["pt1"].to_numpy(float), df["eta1"].to_numpy(float), df["phi1"].to_numpy(float), m)
    e2, px2, py2, pz2 = transverse_to_cartesian(df["pt2"].to_numpy(float), df["eta2"].to_numpy(float), df["phi2"].to_numpy(float), m)
    m2 = (e1 + e2) ** 2 - ((px1 + px2) ** 2 + (py1 + py2) ** 2 + (pz1 + pz2) ** 2)
    return np.sqrt(np.clip(m2, 0.0, None))

def delta_r(eta1, phi1, eta2, phi2):
    dphi = (phi1 - phi2 + np.pi) % (2 * np.pi) - np.pi
    return np.sqrt((eta1 - eta2) ** 2 + dphi**2)

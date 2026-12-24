from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

@dataclass(frozen=True)
class SelectionConfig:
    min_pt_gev: float = 3.0
    max_abs_eta: float = 2.4
    require_opposite_charge: bool = True
    isolation_max_rel: float = 0.15
    z_signal_window_gev: tuple[float, float] = (81.0, 101.0)

def apply_cutflow(df: pd.DataFrame, cfg: SelectionConfig = SelectionConfig()):
    n0 = max(len(df), 1)
    rows = [{"stage": "0_raw", "events": int(len(df)), "eff": 1.0}]
    cur = df[(df["pt1"] >= cfg.min_pt_gev) & (df["pt2"] >= cfg.min_pt_gev)].copy()
    rows.append({"stage": "1_pt", "events": int(len(cur)), "eff": len(cur) / n0})
    cur = cur[(cur["eta1"].abs() <= cfg.max_abs_eta) & (cur["eta2"].abs() <= cfg.max_abs_eta)]
    rows.append({"stage": "2_eta", "events": int(len(cur)), "eff": len(cur) / n0})
    if cfg.require_opposite_charge and {"q1", "q2"}.issubset(cur.columns):
        cur = cur[(cur["q1"] * cur["q2"]) < 0]
        rows.append({"stage": "3_os", "events": int(len(cur)), "eff": len(cur) / n0})
    if {"iso1", "iso2"}.issubset(cur.columns):
        cur = cur[(cur["iso1"] <= cfg.isolation_max_rel) & (cur["iso2"] <= cfg.isolation_max_rel)]
        rows.append({"stage": "4_iso", "events": int(len(cur)), "eff": len(cur) / n0})
    return cur.reset_index(drop=True), rows

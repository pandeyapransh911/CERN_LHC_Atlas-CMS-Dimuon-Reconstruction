from __future__ import annotations
import numpy as np
from scipy.optimize import curve_fit

def _sb_exp(x, s, mu, sig, b, lam):
    return s * np.exp(-0.5 * ((x - mu) / max(sig, 1e-3)) ** 2) + b * np.exp(-lam * (x - x.min()))

def _sb_pow(x, s, mu, sig, b, p):
    return s * np.exp(-0.5 * ((x - mu) / max(sig, 1e-3)) ** 2) + b * (np.maximum(x, 1.0) / max(x.min(), 1.0)) ** (-p)

def fit_resonance_model(masses, bins=84, fit_range=(70.0, 112.0), bkg_model="exponential"):
    counts, edges = np.histogram(masses, bins=bins, range=fit_range)
    centers = 0.5 * (edges[:-1] + edges[1:])
    errors = np.maximum(np.sqrt(counts), 1.0)
    fn = _sb_exp if bkg_model == "exponential" else _sb_pow
    p0 = [max(counts.max() * 0.8, 10.0), 91.1876, 2.6, max(np.median(counts), 1.0), 0.02 if bkg_model == "exponential" else 2.5]
    bounds = ([0, 85, 0.4, 0, -0.5], [np.inf, 97, 14, np.inf, 12])
    popt, _ = curve_fit(fn, centers, counts, p0=p0, sigma=errors, bounds=bounds, maxfev=30000)
    pred = fn(centers, *popt)
    chi2 = float(np.sum(((counts - pred) / errors) ** 2))
    ndf = max(len(centers) - len(popt), 1)
    return {"bkg_model": bkg_model, "mean_gev": float(popt[1]), "sigma_gev": float(abs(popt[2])), "chi2_ndf": chi2 / ndf, "centers": centers, "counts": counts, "errors": errors, "pred": pred}

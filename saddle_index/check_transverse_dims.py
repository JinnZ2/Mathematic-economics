"""Check D4: are the dimensions past p harmonic, and do they couple to the
active ones?

Reviewer: Claude (Opus 5), 2026-12-31. Stdlib + numpy only, no scipy.

Expected output: the inactive dimensions carry MORE variance than the active
ones and their means wander off zero, which no harmonic well permits. The
conformity mean is per-dimension, so they couple to the active dimensions not
at all.
"""
import numpy as np
from numpy.random import default_rng


def run(p, d, seed, n=3000, a=1.0, c=0.8, sigma=0.15, D_mut=0.02, dt=0.01, N=200):
    rng = default_rng(seed)
    Z = rng.normal(0, 3.0, (N, d))
    for _ in range(n):
        mean_z = np.mean(Z, axis=0)
        drift = np.zeros_like(Z)
        for k in range(p):
            zk = Z[:, k]
            drift[:, k] = -(zk**3 - a * zk)
        drift -= c * (Z - mean_z)
        noise = np.sqrt(2 * sigma**2 * dt) * rng.normal(size=(N, d))
        mut = np.zeros_like(Z)
        mut[:, :p] = np.sqrt(2 * D_mut * dt) * rng.normal(size=(N, p))
        Z += drift * dt + noise + mut
    return Z


if __name__ == "__main__":
    print("is the conformity mean per-dimension or global?")
    Zt = np.array([[1., 10.], [3., 30.]])
    print("  np.mean(Z, axis=0) =", np.mean(Zt, axis=0),
          "shape", np.mean(Zt, axis=0).shape)
    print("  so Z - mean_z subtracts each dimension's own mean:")
    print("  conformity couples agents within a dimension, never dimension to dimension")
    print()
    print("D4 -- p=3, d=5, seed 77, 3000 steps")
    Z = run(p=3, d=5, seed=77)
    print("  active   per-dim variance ", np.round(np.var(Z[:, :3], axis=0, ddof=1), 4))
    print("  inactive per-dim variance ", np.round(np.var(Z[:, 3:], axis=0, ddof=1), 4))
    print("  inactive |mean| per dim   ", np.round(np.abs(np.mean(Z[:, 3:], axis=0)), 4))
    print("  (a harmonic well would hold these tighter and pin the mean near zero)")

"""Check D1 and D2: is the locked=True branch an index-1 control?

Reviewer: Claude (Opus 5), 2026-12-31. Stdlib + numpy only, no scipy.
Reimplements only HighDimDiversityModel.step() so the check does not depend on
the rest of the experiment script running.

Expected output: at p=1 the locked and unlocked runs are bit-identical, so the
control is the p=1 condition. At p=3 the clamped dimensions hold MORE variance
than the unclamped ones, so the control inverts.
"""
import numpy as np
from numpy.random import default_rng


class M:
    def __init__(s, N=200, d=6, p=3, a=1.0, c=0.8, sigma=0.15, D_mut=0.02,
                 dt=0.01, init_spread=2.0, seed=None, locked=False):
        s.N = N; s.d = d; s.p = p; s.a = a; s.c = c
        s.sigma = sigma; s.D_mut = D_mut; s.dt = dt; s.locked = locked
        s.rng = default_rng(seed)
        s.Z = s.rng.normal(0, init_spread, (N, d))
        s.t = 0.0

    def div(s):
        return float(np.sum(np.var(s.Z[:, :s.p], axis=0, ddof=1)))

    def step(s):
        mean_z = np.mean(s.Z, axis=0)
        drift = np.zeros_like(s.Z)
        if s.locked:
            z = s.Z[:, 0]
            drift[:, 0] = -(z**3 - s.a * z)
            drift[:, 1:s.p] = drift[:, [0]]      # empty slice when p == 1
        else:
            for k in range(s.p):
                zk = s.Z[:, k]
                drift[:, k] = -(zk**3 - s.a * zk)
        drift -= s.c * (s.Z - mean_z)
        noise = np.sqrt(2 * s.sigma**2 * s.dt) * s.rng.normal(size=(s.N, s.d))
        mut = np.zeros_like(s.Z)
        mut[:, :s.p] = np.sqrt(2 * s.D_mut * s.dt) * s.rng.normal(size=(s.N, s.p))
        s.Z += drift * s.dt + noise + mut


def run(p, locked, seed, n=3000):
    m = M(p=p, d=p + 2, c=0.8, seed=seed, init_spread=3.0, locked=locked)
    for _ in range(n):
        m.step(); m.t += m.dt
    return m.div(), m.Z.copy()


if __name__ == "__main__":
    print("D1 -- p=1, seed 201000 (the control sweep's own seed), 3000 steps")
    du, Zu = run(1, False, 201000)
    dl, Zl = run(1, True, 201000)
    print(f"  unlocked diversity   {du:.10f}")
    print(f"  locked   diversity   {dl:.10f}")
    print(f"  arrays bit-identical {np.array_equal(Zu, Zl)}")
    print()
    print("D2 -- p=3, seed 203000, 3000 steps")
    du3, Zu3 = run(3, False, 203000)
    dl3, Zl3 = run(3, True, 203000)
    print("  per-dim variance unlocked ", np.round(np.var(Zu3[:, :3], axis=0, ddof=1), 4))
    print("  per-dim variance locked   ", np.round(np.var(Zl3[:, :3], axis=0, ddof=1), 4))
    print(f"  total diversity  unlocked  {du3:.4f}")
    print(f"                   locked    {dl3:.4f}")
    print("  dims 1,2 equal to dim 0    ",
          np.allclose(Zl3[:, 1], Zl3[:, 0]) and np.allclose(Zl3[:, 2], Zl3[:, 0]))

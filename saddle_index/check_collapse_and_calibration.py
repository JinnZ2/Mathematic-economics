"""Check D8, D9 and D10: what the `collapsed` flag means, whether a run can reach
the collapse threshold, and whether the calibration can reach its target.

Reviewer: Claude, 2026-12-31. Needs numpy, scipy and matplotlib, because it calls the
filed script's own functions. It doesn't run the experiment. About two minutes.

Expected output: simulate() gives False for a collapse and True for a survival; the
lowest diversity in 100,000 steps stays about 100 times above the 1e-4 threshold or
more, and rises with p; at the lowest c the calibration may use, p=1 stays below the
1.5 target and p=2, 3 and 4 lie above it.
"""
import importlib.util
import os

import matplotlib
matplotlib.use('Agg')

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'saddle_index_experiment_DO_NOT_RUN_AS_IS.py')


def load():
    spec = importlib.util.spec_from_file_location('saddle_script', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if __name__ == '__main__':
    s = load()

    print('D8  the flag')
    m = s.HighDimDiversityModel(p=1, d=3, seed=1, init_spread=3.0)
    print('  threshold so high that the first step collapses:', m.simulate(1.0, collapse_eps=1e9)[:2])
    m = s.HighDimDiversityModel(p=1, d=3, seed=1, init_spread=3.0)
    print('  threshold 0, so the run must survive           :', m.simulate(1.0, collapse_eps=0.0)[:2])

    print('D9  lowest diversity in 100,000 steps, c=0.8, seed 900+p, first 5,000 steps left out of the mean')
    for p in (1, 2, 3, 4):
        m = s.HighDimDiversityModel(p=p, d=p + 2, c=0.8, seed=900 + p, init_spread=3.0)
        low = float('inf')
        total = count = 0
        for i in range(100000):
            m.step()
            m.t += m.dt
            q = m.diversity()
            low = min(low, q)
            if i >= 5000:
                total += q
                count += 1
        print('  p=%d  lowest %.6f  mean %.4f  lowest / threshold %.0f' % (p, low, total / count, low / 1e-4))

    print("D10 diversity at c=0.1, the lowest c allowed, by the script's own estimate_barrier (5 repeats); target 1.5")
    for p in (1, 2, 3, 4):
        print('  p=%d  %.4f' % (p, s.estimate_barrier(p, 0.1, a=1.0, sigma=0.15, D_mut=0.02, N=200)))

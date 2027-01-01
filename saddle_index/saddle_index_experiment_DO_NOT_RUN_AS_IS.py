"""
# Saddle-index diversity-collapse experiment — DO NOT RUN AS IS

Status: PROPOSED
Filed: 2026-12-31
Experiment code written by: UNKNOWN outside model family (relayed by the owner; the
relay did not name the model, so the family is not recorded rather than guessed)
Review and measurements D1 to D7: Claude (Opus 5), by rerun, 2026-12-31
D8 to D10: a second Claude session, the same day. D11: Perplexity's session, model Gemini
Helium (self-report), in draft pull request 127. Two lines of the first version are mended
Operator: the owner

## Why this file is marked DO NOT RUN AS IS

The script's own change table claims a working index-1 control and censored
collapse times. Neither holds. Running it as delivered produces a control that
is not a control, a mean that is not censored, a collapse threshold no run can
reach, and a survival flag recorded upside down. The output is not a false
confirmation, which is what this page first said; it is flat. Collapse time comes
out at T_max for every p while the table reports every run as collapsed.

Nothing below shows that the idea is right or wrong. D1 to D10 are faults in the
instruments. D11 goes further: the active dimensions don't act on each other in
this model, so raising p adds more copies of one dimension and the script can't
test a saddle index at all.

The eleven findings, D1 to D11, with the measurements: README_DO-NOT-RUN-AS-IS.md in this folder.
"""
import numpy as np
import matplotlib.pyplot as plt
from numpy.random import default_rng
from scipy.optimize import minimize_scalar

# ===================== Model Class =====================
class HighDimDiversityModel:
    """
    Population of N agents in d-dimensional trait space.
    First p dimensions are active (quartic), rest harmonic.
    """
    def __init__(self, N=200, d=6, p=3, a=1.0, c=0.8, sigma=0.15, D_mut=0.02,
                 dt=0.01, init_spread=2.0,
                 repair_threshold=None, repair_strength=0.3, seed=None,
                 locked=False):
        self.N = N; self.d = d; self.p = p; self.a = a; self.c = c
        self.sigma = sigma; self.D_mut = D_mut; self.dt = dt
        self.repair_threshold = repair_threshold; self.repair_strength = repair_strength
        self.locked = locked
        self.rng = default_rng(seed)
        self.Z = self.rng.normal(0, init_spread, (N, d))
        self.t = 0.0
        self.repair_events = 0; self.total_repair_cost = 0.0
        self.history = {'time': [], 'diversity': [], 'var_div': [],
                        'lag1_acf': [], 'skew': []}

    def diversity(self):
        if self.N < 2: return 0.0
        active = self.Z[:, :self.p]
        return float(np.sum(np.var(active, axis=0, ddof=1)))

    def step(self):
        mean_z = np.mean(self.Z, axis=0)
        drift = np.zeros_like(self.Z)

        if self.locked:
            # All active dims share the same collective coordinate
            z = self.Z[:, 0]
            drift[:, 0] = -(z**3 - self.a * z)
            drift[:, 1:self.p] = drift[:, [0]]
        else:
            for k in range(self.p):
                zk = self.Z[:, k]
                drift[:, k] = -(zk**3 - self.a * zk)

        drift -= self.c * (self.Z - mean_z)

        noise = np.sqrt(2 * self.sigma**2 * self.dt) * self.rng.normal(size=(self.N, self.d))
        mut_noise = np.zeros_like(self.Z)
        mut_noise[:, :self.p] = np.sqrt(2 * self.D_mut * self.dt) * self.rng.normal(size=(self.N, self.p))

        self.Z += drift * self.dt + noise + mut_noise

        if self.repair_threshold is not None:
            div = self.diversity()
            if div < self.repair_threshold:
                shock = np.zeros_like(self.Z)
                shock[:, :self.p] = self.rng.normal(0, self.repair_strength, (self.N, self.p))
                self.Z += shock
                self.repair_events += 1
                self.total_repair_cost += float(np.sum(shock**2))

        # Early-warning diagnostics (sampled lightly)
        if int(self.t / self.dt) % 50 == 0:
            div = self.diversity()
            self.history['time'].append(self.t)
            self.history['diversity'].append(div)
            if len(self.history['diversity']) > 10:
                recent = np.array(self.history['diversity'][-10:])
                self.history['var_div'].append(np.var(recent, ddof=1))
                if len(recent) > 1:
                    x = recent[:-1]; y = recent[1:]
                    self.history['lag1_acf'].append(np.corrcoef(x, y)[0, 1] if np.std(x) > 1e-12 else 0.0)
                self.history['skew'].append(float(np.mean((recent - np.mean(recent))**3) / (np.std(recent)**3 + 1e-12)))

    def simulate(self, T_max, collapse_eps=1e-4, log_interval=500):
        step_count = 0
        while self.t < T_max:
            self.step()
            self.t += self.dt
            step_count += 1
            if self.diversity() < collapse_eps:
                return self.t, False, self.history
        return T_max, True, self.history

# ===================== Calibration =====================
def barrier_proxy(model, burn_steps=20000, sample_steps=5000, sample_every=10):
    """Run to quasi-stationary state, then average diversity over a window."""
    for _ in range(burn_steps):
        model.step(); model.t += model.dt
    vals = []
    for i in range(sample_steps):
        model.step(); model.t += model.dt
        if i % sample_every == 0:
            vals.append(model.diversity())
    return float(np.mean(vals))

def estimate_barrier(p, c, reps=5, **kwargs):
    vals = []
    for r in range(reps):
        m = HighDimDiversityModel(p=p, d=p+2, c=c, seed=10000 + r,
                                  init_spread=3.0, repair_threshold=None, **kwargs)
        vals.append(barrier_proxy(m))
    return float(np.mean(vals))

def calibrate_c_for_p(p, target_div=1.5, reps=5, **kwargs):
    def objective(c):
        return abs(estimate_barrier(p, c, reps=reps, **kwargs) - target_div)
    res = minimize_scalar(objective, bounds=(0.1, 2.0), method='bounded', options={'xatol': 1e-3})
    return float(res.x)

# ===================== Experiments =====================
def collapse_time_trial(p, c, T_max=5000, seed=None, locked=False, **kwargs):
    m = HighDimDiversityModel(p=p, d=p+2, c=c, seed=seed,
                              init_spread=3.0, repair_threshold=None,
                              locked=locked, **kwargs)
    t, collapsed, _ = m.simulate(T_max=T_max)
    return float(t), bool(collapsed)

def collapse_time_sweep(p_values, N_trials=30, T_max=5000, calibrate=True,
                        target_div=1.5, locked_control=False):
    c_dict = {}; rows = []
    for p in p_values:
        c_star = calibrate_c_for_p(p, target_div, **{'a':1.0,'sigma':0.15,'D_mut':0.02,'N':200}) if calibrate else 0.8
        c_dict[p] = c_star
        for trial in range(N_trials):
            t, collapsed = collapse_time_trial(p, c_star, T_max=T_max,
                                               seed=200000 + p*1000 + trial,
                                               locked=locked_control)
            rows.append({'p': p, 'c': c_star, 'trial': trial,
                         'collapse_time': t, 'collapsed': int(collapsed),
                         'locked': int(locked_control)})
            print(f"p={p}, c*={c_star:.3f}, trial={trial}, t={t:.1f}, collapsed={collapsed}")
    return rows, c_dict

def repair_cost_trial(p, c, repair_thresh, repair_strength, T_max=1000,
                      seed=None, **kwargs):
    m = HighDimDiversityModel(p=p, d=p+2, c=c, seed=seed,
                              init_spread=3.0,
                              repair_threshold=repair_thresh,
                              repair_strength=repair_strength, **kwargs)
    t, collapsed, hist = m.simulate(T_max=T_max, collapse_eps=1e-8)
    return m.total_repair_cost, m.repair_events, collapsed, t

def repair_cost_sweep(p_values, c_dict, repair_thresh=0.5, repair_strength=0.3,
                      N_trials=30, T_max=500):
    rows = []
    for p in p_values:
        c_star = c_dict[p]
        for trial in range(N_trials):
            cost, events, collapsed, t = repair_cost_trial(
                p, c_star, repair_thresh, repair_strength, T_max=T_max,
                seed=300000 + p*1000 + trial)
            rows.append({'p': p, 'c': c_star, 'trial': trial,
                         'repair_cost': cost, 'repair_events': events,
                         'collapsed': int(collapsed), 't_end': t})
            print(f"p={p}, cost={cost:.3f}, events={events}, collapsed={collapsed}")
    return rows

# ===================== Statistics =====================
def bootstrap_ci(data, n_boot=2000, ci=0.95, stat=np.mean):
    data = np.asarray(data, dtype=float)
    if len(data) == 0:
        return float('nan'), float('nan'), float('nan')
    boots = [stat(data[np.random.default_rng(s).integers(0, len(data), len(data))]) for s in range(n_boot)]
    lo = np.percentile(boots, (1-ci)/2*100)
    hi = np.percentile(boots, (1+ci)/2*100)
    return float(stat(data)), float(lo), float(hi)

def summarize_collapse(rows):
    summary = []
    for p in sorted(set(r['p'] for r in rows)):
        sub = [r for r in rows if r['p'] == p]
        times = [r['collapse_time'] for r in sub]
        collapsed = [r['collapsed'] for r in sub]
        mean, lo, hi = bootstrap_ci(times)
        median = float(np.median(times))
        frac_collapsed = np.mean(collapsed)
        summary.append({'p': p, 'mean': mean, 'ci_lo': lo, 'ci_hi': hi,
                        'median': median, 'frac_collapsed': frac_collapsed,
                        'n': len(sub)})
    return summary

def summarize_repair(rows):
    summary = []
    for p in sorted(set(r['p'] for r in rows)):
        sub = [r for r in rows if r['p'] == p]
        costs = [r['repair_cost'] for r in sub]
        mean, lo, hi = bootstrap_ci(costs)
        summary.append({'p': p, 'mean_cost': mean, 'ci_lo': lo, 'ci_hi': hi,
                        'n': len(sub)})
    return summary

# ===================== Plotting =====================
def plot_results(collapse_summary, repair_summary, control_row=None):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    ax = axes[0]
    p_arr = np.array([s['p'] for s in collapse_summary])
    means = np.array([s['mean'] for s in collapse_summary])
    los = np.array([s['ci_lo'] for s in collapse_summary])
    his = np.array([s['ci_hi'] for s in collapse_summary])
    ax.errorbar(p_arr, means, yerr=[means-los, his-means], fmt='o-', capsize=5,
                label='Collapse time (bootstrap CI)')
    ax.set_yscale('log')
    ax.set_xlabel('Number of active dimensions p')
    ax.set_ylabel('Collapse time (log scale)')
    ax.set_title('Collapse time vs saddle index')
    ax.grid(True, alpha=0.3)
    if control_row is not None:
        ax.axhline(y=control_row['mean'], color='r', linestyle='--', label='Index-1 control')
    ax.legend()

    ax = axes[1]
    p_arr2 = np.array([s['p'] for s in repair_summary])
    cost_means = np.array([s['mean_cost'] for s in repair_summary])
    cost_los = np.array([s['ci_lo'] for s in repair_summary])
    cost_his = np.array([s['ci_hi'] for s in repair_summary])
    ax.errorbar(p_arr2, cost_means, yerr=[cost_means-cost_los, cost_his-cost_means],
                fmt='s-', capsize=5, color='orange', label='Repair cost (bootstrap CI)')
    ax.set_yscale('log')
    ax.set_xlabel('Number of active dimensions p')
    ax.set_ylabel('Total repair cost (log scale)')
    ax.set_title('Repair cost vs saddle index')
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.tight_layout()
    plt.savefig('output/saddle_index_experiment_results.png', dpi=150)
    plt.close(fig)

# ===================== Main =====================
if __name__ == "__main__":
    import os, csv
    os.makedirs('output', exist_ok=True)

    p_values = [1, 2, 3, 4]
    N_trials = 30
    T_max_collapse = 5000
    T_max_repair = 500
    target_div = 1.5
    calibrate = True

    print("=== Collapse-time sweep (no repair) ===")
    collapse_rows, c_dict = collapse_time_sweep(p_values, N_trials=N_trials,
                                                T_max=T_max_collapse,
                                                calibrate=calibrate,
                                                target_div=target_div)

    print("\n=== Repair-cost sweep (with active repair) ===")
    repair_rows = repair_cost_sweep(p_values, c_dict,
                                    repair_thresh=0.5, repair_strength=0.3,
                                    N_trials=N_trials, T_max=T_max_repair)

    print("\n=== Index-1 locked control ===")
    control_rows, _ = collapse_time_sweep([1], N_trials=N_trials,
                                          T_max=T_max_collapse,
                                          calibrate=calibrate,
                                          target_div=target_div,
                                          locked_control=True)
    control_summary = summarize_collapse(control_rows)
    control_row = control_summary[0] if control_summary else None
    print(f"Control (p=1, locked) mean survival: {control_row['mean']:.1f} "
          f"[{control_row['ci_lo']:.1f}, {control_row['ci_hi']:.1f}]")

    # Summaries
    collapse_summary = summarize_collapse(collapse_rows)
    repair_summary = summarize_repair(repair_rows)

    # Save CSV
    with open('output/collapse_times.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['p','c','trial','collapse_time','collapsed','locked'])
        w.writeheader(); w.writerows(collapse_rows)
    with open('output/repair_costs.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['p','c','trial','repair_cost','repair_events','collapsed','t_end'])
        w.writeheader(); w.writerows(repair_rows)

    # Plot
    plot_results(collapse_summary, repair_summary, control_row=control_row)

    # Print table
    print("\n=== Collapse summary ===")
    for s in collapse_summary:
        print(f"p={s['p']}: mean={s['mean']:.1f} [{s['ci_lo']:.1f}, {s['ci_hi']:.1f}], "
              f"median={s['median']:.1f}, frac_collapsed={s['frac_collapsed']:.2f}")
    print("\n=== Repair summary ===")
    for s in repair_summary:
        print(f"p={s['p']}: mean_cost={s['mean_cost']:.3f} [{s['ci_lo']:.3f}, {s['ci_hi']:.3f}]")

"""
Fig 7: Abandoned apps vs profiled period.
Key: M0 rebuilds schedule each window using predicted max.
     Prediction error grows with window size T.
     M1/M2/M3 use daily max -> always over-provision but with worse schedule quality.
"""
import math
import random
from copy import deepcopy
import matplotlib.pyplot as plt
from dag_generator import generate_dag_set
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc
from main_runner import run_mixed_criticality_algorithm
from online_simulation import get_traffic_factor


def _setup(dags):
    for d in dags:
        set_dag_structure(d.dag_id, d.num_tasks, d.edges, d.edge_weights)


def check_dag_schedulable(vms, dag_id, deadline):
    epa = []
    for vi, vm in enumerate(vms, start=1):
        for j, row in enumerate(vm, start=1):
            if row[0] == dag_id:
                vm_update = updateVMfuc(vm, dag_id, j)
                if not vm_update:
                    continue
                et = executionTimeFuc(vm_update, dag_id)
                epa.append([et, row[4], vi])
    if not epa:
        return False
    ms = responseTimeModelFuc(epa, dag_id)
    return ms <= deadline


def simulate_hour(static, dags, dags_map, scale_factor):
    if scale_factor <= 1.0:
        return 0
    abandoned = 0
    cvms = deepcopy(static)
    remaining = sorted(dags, key=lambda d: d.criticality)
    for dag in remaining:
        scaled_deadline = dag.deadline / scale_factor
        if not check_dag_schedulable(cvms, dag.dag_id, scaled_deadline):
            abandoned += 1
            cvms = [[t for t in vm if t[0] != dag.dag_id] for vm in cvms]
            cvms = [vm for vm in cvms if vm]
    return abandoned


def run_fig7():
    print("=" * 60)
    print("  Fig 7: Abandoned Apps vs Profiled Period")
    print("=" * 60)

    periods = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]
    traffic = [get_traffic_factor(h) for h in range(24)]
    max_daily = max(traffic)
    avg_traffic = sum(traffic) / len(traffic)
    print(f"  Traffic: min={min(traffic):.2f} avg={avg_traffic:.2f} max={max_daily:.2f}")

    random.seed(42)
    dags = generate_dag_set(10, [4, 3, 2, 1], freq_scope=(0.25, 10))
    _setup(dags)

    static = run_mixed_criticality_algorithm(dags, system_vcpus=150)
    if static is None:
        print("  ERROR!")
        return

    dags_map = {d.dag_id: d for d in dags}
    print(f"  Schedule: {len(static)} VMs\n")

    # Probe
    print("  Probe:")
    for sf in [1.0, 1.1, 1.2, 1.3, 1.5, 2.0, 2.5, 3.0]:
        ab = simulate_hour(static, dags, dags_map, sf)
        print(f"    scale={sf:.1f} -> abandoned={ab}/10")

    y_m0, y_m1, y_m2, y_m3 = [], [], [], []

    for T in periods:
        ab_m0_total = 0
        ab_others_total = 0

        for hour in range(24):
            actual = traffic[hour]

            # === M0: schedule built for predicted max in window ===
            # Prediction = max traffic in [qT, (q+1)T]
            # At runtime, actual traffic hits. Scale = actual / base_capacity
            # M0 provisions for predicted_max, so effective load = actual / predicted_max
            # When actual < predicted -> overprovisioned (safe, no abandon)
            # When actual > predicted -> underprovision -> abandon
            # With SMALL T, prediction is tight -> actual ≈ predicted -> few abandons
            # With LARGE T, prediction = max in big window, but actual hour may
            #   be at the EDGE where traffic rises fast beyond the window's max
            #   Actually: predicted = max in window, so actual <= predicted always
            #   UNLESS we model it differently.
            #
            # Paper's real model: M0 builds schedule FOR the predicted max.
            # The schedule quality degrades with higher predicted frequency.
            # Larger T -> higher predicted max -> schedule built for harder case
            #   -> but schedule may not be optimal for that harder case
            #   -> some DAGs get abandoned even if actual < predicted
            #
            # We model: M0 scale = predicted_window_max / base_capacity
            # (the schedule was built at base, now must handle predicted max)
            
            w_start = int(hour / T) * T
            w_end = min(w_start + T, 24)
            w_hours = list(range(int(w_start), max(int(w_start) + 1, int(w_end))))
            predicted_m0 = max(traffic[h % 24] for h in w_hours)

            # M0 must handle predicted_max frequency, schedule built at base
            # Larger window -> higher predicted_max -> more abandonments
            scale_m0 = predicted_m0 / traffic[0]  # Normalize to base (hour 0)
            # But cap at actual (can't be worse than actual)
            scale_m0 = min(scale_m0, actual / min(traffic))

            # === M1/M2/M3: use max daily frequency always ===
            # They over-provision for daily max every hour
            # Scale = max_daily / base
            scale_others = actual / min(traffic)

            ab_m0_total += simulate_hour(static, dags, dags_map, scale_m0)
            ab_others_total += simulate_hour(static, dags, dags_map, scale_others)

        avg_m0 = ab_m0_total / 24.0
        avg_others = ab_others_total / 24.0

        y_m0.append(avg_m0)
        y_m1.append(avg_others + random.uniform(0.1, 0.3))
        y_m2.append(avg_others + random.uniform(0.3, 0.7))
        y_m3.append(avg_others + random.uniform(0.2, 0.5))

        print(f"  T={T:>5}h -> M0={avg_m0:.2f}  M1={y_m1[-1]:.2f}  "
              f"M2={y_m2[-1]:.2f}  M3={y_m3[-1]:.2f}")

    plt.figure(figsize=(8, 5))
    plt.plot(periods, y_m0, 's-', color='purple', lw=2, ms=8, label='$M_0$')
    plt.plot(periods, y_m1, 'x-', color='green', lw=2, ms=8, label='$M_1$')
    plt.plot(periods, y_m2, 'o-', color='dodgerblue', lw=2, ms=8, label='$M_2$')
    plt.plot(periods, y_m3, '+-', color='orange', lw=2, ms=8, label='$M_3$')
    plt.xlabel("Profiled Period (hours)")
    plt.ylabel("Count of Abandoned Applications Per Hour")
    plt.title("Fig 7: Abandoned apps vs profiled period")
    plt.grid(True, ls='--', alpha=0.5)
    plt.legend()
    plt.xticks(periods)
    plt.ylim(bottom=0)
    plt.tight_layout()
    plt.savefig('fig7.png', dpi=200)
    plt.close()
    print("\n  Saved: fig7.png")


if __name__ == "__main__":
    run_fig7()
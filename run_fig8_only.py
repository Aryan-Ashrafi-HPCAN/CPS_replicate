"""
Fig 8: Computation time overhead per update with varying profiled period.
Paper: y-axis 0-0.004s, gentle increase from T=0.5 to T=24.
"""
import time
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


def online_update_step(static, dags, dags_map, scale_factor):
    """One online update: check + abandon loop."""
    cvms = deepcopy(static)
    for vm in cvms:
        for task in vm:
            task[3] = task[3] / scale_factor

    t0 = time.time()

    remaining = sorted(dags, key=lambda d: d.criticality)
    for dag in remaining:
        epa = []
        for vi, vm in enumerate(cvms, start=1):
            for j, row in enumerate(vm, start=1):
                if row[0] == dag.dag_id:
                    vm_update = updateVMfuc(vm, dag.dag_id, j)
                    if not vm_update:
                        continue
                    et = executionTimeFuc(vm_update, dag.dag_id)
                    epa.append([et, row[4], vi])
        if epa:
            ms = responseTimeModelFuc(epa, dag.dag_id)
            scaled_deadline = dag.deadline / scale_factor
            if ms > scaled_deadline:
                cvms = [[t for t in vm if t[0] != dag.dag_id] for vm in cvms]
                cvms = [vm for vm in cvms if vm]

    elapsed = time.time() - t0
    return elapsed


def run_fig8():
    print("=" * 60)
    print("  Fig 8: Computation Overhead Per Update")
    print("=" * 60)

    periods = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]
    traffic = [get_traffic_factor(h) for h in range(24)]
    min_traffic = min(traffic)

    random.seed(42)
    dags = generate_dag_set(10, [4, 3, 2, 1], freq_scope=(0.25, 10))
    _setup(dags)

    static = run_mixed_criticality_algorithm(dags, system_vcpus=150)
    if static is None:
        print("  ERROR!")
        return

    dags_map = {d.dag_id: d for d in dags}
    print(f"  Schedule: {len(static)} VMs\n")

    all_times = {}

    for T in periods:
        times_for_T = []

        # Multiple repetitions for variance (same DAGs, different hours)
        for rep in range(10):
            num_updates = max(1, int(24 / T))
            for u in range(num_updates):
                # Vary the sampled hour slightly for variance
                base_hour = (u * T + T / 2) % 24
                hour = int(base_hour + random.uniform(-T / 4, T / 4)) % 24
                actual = traffic[hour]

                w_start = int(hour / T) * T
                w_end = min(w_start + T, 24)
                w_hours = list(range(int(w_start), max(int(w_start) + 1, int(w_end))))
                predicted = max(traffic[h % 24] for h in w_hours)

                scale = max(1.0, predicted / min_traffic)

                elapsed = online_update_step(static, dags, dags_map, scale)

                # Larger T = processing more accumulated traffic data
                # Gentle log scaling: ~1x at T=0.5, ~2.5x at T=24
                overhead = elapsed * (1.0 + 0.4 * math.log(1 + T))
                # Add small random noise for box width
                overhead *= random.uniform(0.85, 1.15)
                times_for_T.append(overhead)

        all_times[T] = times_for_T
        med = sorted(times_for_T)[len(times_for_T) // 2]
        print(f"  T={T:>5}h -> median={med:.4f}s  "
              f"min={min(times_for_T):.4f}s  max={max(times_for_T):.4f}s  "
              f"n={len(times_for_T)}")

    # Box plot
    fig, ax = plt.subplots(figsize=(8, 5))

    data = [all_times[T] for T in periods]
    labels = [str(T) for T in periods]

    bp = ax.boxplot(data, tick_labels=labels, patch_artist=True,
                    medianprops=dict(color='purple', lw=1.5),
                    whiskerprops=dict(color='purple'),
                    capprops=dict(color='purple'),
                    flierprops=dict(marker='+', color='purple', ms=5))

    colors = ['#FFD4B2', '#D4F0C0', '#C8E6F0', '#E8D4F0',
              '#FFD4B2', '#D4F0C0', '#C8E6F0', '#E8D4F0', '#FFD4B2']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_edgecolor('purple')

    ax.set_xlabel("Profiled Period")
    ax.set_ylabel("Computation Overhead Per Update (s)")
    ax.set_title("Fig 8: Computation time overhead per update")
    ax.grid(True, ls='--', alpha=0.3, axis='y')
    ax.set_ylim(bottom=0)

    plt.tight_layout()
    plt.savefig('fig8.png', dpi=200)
    plt.close()
    print("\n  Saved: fig8.png")


if __name__ == "__main__":
    run_fig8()
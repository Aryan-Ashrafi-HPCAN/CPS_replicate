import math
import random
from copy import deepcopy
import matplotlib.pyplot as plt

from dag_generator import generate_dag_set
from main_runner import run_mixed_criticality_algorithm
from responseTimeModelFuc import set_dag_structure
from online_simulation import get_traffic_factor, check_system_schedulability


PROFILED_PERIODS = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]


def predicted_max_multiplier_for_hour(hour: int, T_hours: float) -> float:
    """
    Paper: fmax_i(qT) = max_{qT < t <= (q+1)T} f_i(t). :contentReference[oaicite:4]{index=4}
    We implement it for traffic multiplier over the window containing 'hour'.
    Since our simulation uses hourly steps, we sample multipliers at integer hours
    within that window.
    """
    q = math.floor(hour / T_hours)
    start = q * T_hours
    end = (q + 1) * T_hours

    # Sample at integer hours that fall into (start, end]
    # (good enough given our hour-by-hour sim)
    candidates = []
    for h in range(24):
        if (h > start) and (h <= end):
            candidates.append(get_traffic_factor(h))

    # If window is very small and no integer hour falls inside, fallback to current hour
    if not candidates:
        candidates = [get_traffic_factor(hour)]

    return max(candidates)


def run_one_profiled_period_M0(T_hours: float, system_vcpus=200, num_dags=15, seed=42) -> float:
    random.seed(seed)

    # 1) Generate DAGs
    dags = generate_dag_set(num_dags=num_dags, criticalities=[4, 3, 2, 1])

    # 2) Register DAG structures (required by responseTimeModelFuc) :contentReference[oaicite:5]{index=5}
    for dag in dags:
        binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
        set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)

    # 3) Build static schedule (SL1 baseline) :contentReference[oaicite:6]{index=6}
    static_schedule = run_mixed_criticality_algorithm(dags, system_vcpus=system_vcpus)
    if static_schedule is None:
        # If static schedule can't be built, treat as worst case (abandon everything)
        return float(num_dags)

    dags_map = {d.dag_id: d for d in dags}

    hourly_abandoned = []

    # 4) Simulate 24 hours; each hour uses predicted max multiplier in the current T-window :contentReference[oaicite:7]{index=7}
    for hour in range(24):
        mult = predicted_max_multiplier_for_hour(hour, T_hours)

        # Start from baseline static schedule every hour (SqT starts as SL1 in Algorithm 3) :contentReference[oaicite:8]{index=8}
        current_vms = deepcopy(static_schedule)

        # Update periods/deadlines based on predicted max multiplier (freq ↑ => period ↓)
        for vm in current_vms:
            for task in vm:
                dag = dags_map[task[0]]
                task[1] = dag.period / mult
                task[3] = dag.deadline / mult

        abandoned_count = 0

        # Abandon lowest criticality until schedulable (Algorithm 3 loop) :contentReference[oaicite:9]{index=9}
        while True:
            ok, failed_dag_id = check_system_schedulability(current_vms, dags_map)  # :contentReference[oaicite:10]{index=10}
            if ok:
                break

            # Find lowest-criticality DAG currently present
            present = set()
            for vm in current_vms:
                for t in vm:
                    present.add(t[0])
            if not present:
                break

            candidate = min(present, key=lambda did: dags_map[did].criticality)

            # Optional tie-break: if the failed DAG is among lowest criticality, drop it
            mincrit = dags_map[candidate].criticality
            if failed_dag_id in present and dags_map[failed_dag_id].criticality == mincrit:
                candidate = failed_dag_id

            abandoned_count += 1

            # Remove all tasks of that DAG
            new_vms = []
            for vm in current_vms:
                keep = [t for t in vm if t[0] != candidate]
                if keep:
                    new_vms.append(keep)
            current_vms = new_vms

        hourly_abandoned.append(abandoned_count)

    # Average abandoned apps per hour (matches Fig.7 y-axis label in screenshot)
    return sum(hourly_abandoned) / len(hourly_abandoned)


def main():
    y_m0 = []
    for T in PROFILED_PERIODS:
        avg_abandoned = run_one_profiled_period_M0(T_hours=T, system_vcpus=200, num_dags=15, seed=42)
        y_m0.append(avg_abandoned)
        print(f"T={T:>4}h  -> avg abandoned/hour = {avg_abandoned:.3f}")

    # Plot like the screenshot (single purple curve for M0)
    plt.figure(figsize=(10, 6))
    plt.plot(PROFILED_PERIODS, y_m0, marker='s', linewidth=2, label='M0')
    plt.xlabel("Profiled Period (hours)")
    plt.ylabel("Avg. Abandoned Applications per Hour")
    plt.title("Replication of Fig. 7 (Profiled Period vs Abandonment) — M0")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.savefig("replication_fig7_profiled_period_M0.png", dpi=200)
    plt.show()


if __name__ == "__main__":
    main()

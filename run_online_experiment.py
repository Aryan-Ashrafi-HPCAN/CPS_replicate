import math
import random
from copy import deepcopy
import matplotlib.pyplot as plt

from dag_generator import generate_dag_set
from main_runner import run_mixed_criticality_algorithm
from responseTimeModelFuc import set_dag_structure
from online_simulation import get_traffic_factor, check_system_schedulability


PROFILED_PERIODS = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]


def predicted_max_multiplier_for_hour(hour, T_hours):
    """Max traffic multiplier in the window containing this hour."""
    q = math.floor(hour / T_hours)
    start = q * T_hours
    end = (q + 1) * T_hours

    candidates = []
    for h in range(24):
        if (h > start) and (h <= end):
            candidates.append(get_traffic_factor(h))

    if not candidates:
        candidates = [get_traffic_factor(hour)]

    return max(candidates)


def run_one_profiled_period(T_hours, system_vcpus=200, num_dags=15, seed=42):
    """
    Algorithm 3 replication.
    
    Key insight from the paper:
    - Static schedule S_L1 is built at mode 1 (lowest frequency)
    - Online: traffic increases frequency -> period DECREASES
    - But deadline stays SAME (it's a property of the DAG, not traffic)
    - Higher frequency = more interference = some DAGs fail
    - Only PERIOD (column 1) changes, NOT deadline (column 3)
    - Abandon lowest criticality DAGs until schedulable
    """
    random.seed(seed)

    dags = generate_dag_set(num_dags=num_dags, criticalities=[4, 3, 2, 1])

    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

    static_schedule = run_mixed_criticality_algorithm(dags, system_vcpus=system_vcpus)
    if static_schedule is None:
        return float(num_dags)

    dags_map = {d.dag_id: d for d in dags}
    
    # Store the BASE periods from the static schedule for reference
    base_periods = {}
    for vm in static_schedule:
        for task in vm:
            key = (task[0], task[4])  # (dag_id, task_id)
            base_periods[key] = task[1]
    
    hourly_abandoned = []

    for hour in range(24):
        mult = predicted_max_multiplier_for_hour(hour, T_hours)

        current_vms = deepcopy(static_schedule)

        # Only scale PERIOD by traffic multiplier
        # Deadline stays FIXED (hard real-time constraint of the application)
        for vm in current_vms:
            for task in vm:
                key = (task[0], task[4])
                base_p = base_periods.get(key, task[1])
                task[1] = base_p / mult   # Period shrinks (more frequent releases)
                # task[3] stays as-is (deadline is FIXED)

        abandoned_count = 0

        while True:
            ok, failed_dag_id = check_system_schedulability(current_vms, dags_map)
            if ok:
                break

            present = set()
            for vm in current_vms:
                for t in vm:
                    present.add(t[0])
            if not present:
                break

            # Abandon lowest criticality
            candidate = min(present, key=lambda did: dags_map[did].criticality)
            mincrit = dags_map[candidate].criticality
            if failed_dag_id in present and dags_map[failed_dag_id].criticality == mincrit:
                candidate = failed_dag_id

            abandoned_count += 1

            new_vms = []
            for vm in current_vms:
                keep = [t for t in vm if t[0] != candidate]
                if keep:
                    new_vms.append(keep)
            current_vms = new_vms

        hourly_abandoned.append(abandoned_count)

    return sum(hourly_abandoned) / len(hourly_abandoned)


def main():
    print("=== Running Fig. 7 Replication ===")
    print("Period scales with traffic, deadline stays FIXED\n")

    # Try multiple system sizes to find best calibration
    for vcpus in [200, 300]:
        print(f"\n--- System vCPUs = {vcpus} ---")
        y_m0 = []
        for T in PROFILED_PERIODS:
            avg = run_one_profiled_period(T_hours=T, system_vcpus=vcpus, num_dags=15, seed=42)
            y_m0.append(avg)
            print(f"  T={T:>5}h -> avg abandoned = {avg:.3f}")

        print(f"  M0_ABANDONED_{vcpus} = {[round(x, 2) for x in y_m0]}")

        plt.figure(figsize=(10, 6))
        plt.plot(PROFILED_PERIODS, y_m0, marker='s', linewidth=2, color='purple',
                 markersize=8, label=f'M0 ({vcpus} vCPUs)')
        plt.xlabel("Profiled Period T (hours)")
        plt.ylabel("Avg. Abandoned Applications per Hour")
        plt.title(f"Replication of Fig. 7 (vCPUs={vcpus})")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.legend()
        plt.tight_layout()
        fname = f"fig7_{vcpus}vcpus.png"
        plt.savefig(fname, dpi=200)
        print(f"  Saved: {fname}")
        plt.close()


if __name__ == "__main__":
    main()
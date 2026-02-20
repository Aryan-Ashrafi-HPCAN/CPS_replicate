# FileName: online_simulation.py
import math
import random
from copy import deepcopy

from dag_generator import generate_dag_set
from main_runner import run_mixed_criticality_algorithm
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc


def get_traffic_factor(hour):
    """
    Simulates traffic flow similar to Fig. 1 (bell curve peaking at ~14:00).
    Returns a frequency multiplier in roughly [0.25, 4.0].
    """
    peak = 14
    sigma = 4
    base_load = 0.25
    factor = math.exp(-((hour - peak) ** 2) / (2 * sigma ** 2))
    return base_load + (4.0 - base_load) * factor


def check_system_schedulability(vms, dags_map):
    """
    Checks ALL DAGs in the current VM configuration meet their deadlines.
    Returns (True, None) or (False, failed_dag_id).
    """
    present_dag_ids = set()
    for vm in vms:
        for task in vm:
            present_dag_ids.add(task[0])

    for dag_id in present_dag_ids:
        if dag_id not in dags_map:
            continue

        exec_priority_array = []
        deadline = None

        for vm_idx, vm in enumerate(vms, start=1):
            for j, task in enumerate(vm, start=1):
                if task[0] == dag_id:
                    deadline = task[3]
                    vm_update = updateVMfuc(vm, dag_id, j)
                    exec_time_j = executionTimeFuc(vm_update, dag_id)
                    priority = task[4]
                    exec_priority_array.append([exec_time_j, priority, vm_idx])

        if not exec_priority_array or deadline is None:
            continue

        makespan = responseTimeModelFuc(exec_priority_array, dag_id)
        if makespan > deadline:
            return False, dag_id

    return True, None


def predicted_max_multiplier(hour, T_hours):
    """
    Paper Eq: f_i^max(qT) = max f_i(t) for qT < t <= (q+1)T.
    """
    q = math.floor(hour / T_hours)
    start = q * T_hours
    end = (q + 1) * T_hours

    candidates = []
    for h in range(24):
        if h > start and h <= end:
            candidates.append(get_traffic_factor(h))

    if not candidates:
        candidates = [get_traffic_factor(hour)]

    return max(candidates)


def algorithm_3_online_management(static_schedule, dags, system_vcpus, T_hours=1.0):
    """
    Algorithm 3: Online Management by Frequency Prediction.
    """
    print(f"\n=== Algorithm 3: Online Simulation (T={T_hours}h) ===")

    dags_map = {d.dag_id: d for d in dags}
    hourly_abandoned = []

    for t in range(24):
        traffic_mult = predicted_max_multiplier(t, T_hours)
        current_vms = deepcopy(static_schedule)

        # Scale periods/deadlines by traffic multiplier
        for vm in current_vms:
            for task in vm:
                dag = dags_map.get(task[0])
                if dag:
                    task[1] = dag.period / traffic_mult
                    task[3] = dag.deadline / traffic_mult

        abandoned_count = 0

        # Algorithm 3 loop: abandon lowest criticality until schedulable
        while True:
            is_ok, failed_dag_id = check_system_schedulability(current_vms, dags_map)
            if is_ok:
                break

            present = set()
            for vm in current_vms:
                for task in vm:
                    present.add(task[0])

            if not present:
                break

            # Find lowest-criticality DAG
            candidate = min(present, key=lambda did: dags_map[did].criticality)
            min_crit = dags_map[candidate].criticality

            # Tie-break: prefer the one that actually failed
            if (failed_dag_id in present and
                    dags_map[failed_dag_id].criticality == min_crit):
                candidate = failed_dag_id

            abandoned_count += 1

            # Remove all tasks of that DAG
            new_vms = []
            for vm in current_vms:
                keep = [task for task in vm if task[0] != candidate]
                if keep:
                    new_vms.append(keep)
            current_vms = new_vms

        hourly_abandoned.append(abandoned_count)
        print(f"  Hour {t:02d}: traffic={traffic_mult:.2f}x, abandoned={abandoned_count}")

    avg = sum(hourly_abandoned) / len(hourly_abandoned)
    print(f"  Average abandoned/hour: {avg:.2f}")
    return hourly_abandoned, avg


if __name__ == "__main__":
    random.seed(42)
    print("Building static schedule...")
    dags = generate_dag_set(num_dags=15, criticalities=[4, 3, 2, 1])

    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

    static_vms = run_mixed_criticality_algorithm(dags, system_vcpus=200)

    if static_vms:
        algorithm_3_online_management(static_vms, dags, system_vcpus=200, T_hours=1.0)
    else:
        print("Static scheduling failed.")
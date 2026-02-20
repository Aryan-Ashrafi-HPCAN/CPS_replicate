# FileName: main_runner.py
import random
from copy import deepcopy
from dag_generator import generate_dag_set, DAG
from heft_rank import calculate_upward_rank
from responseTimeModelFuc import set_dag_structure
from responseTimeMergeFuc import responseTimeMergeFuc
from responseTimeSepFuc import responseTimeSepFuc


def solve_allocation_incremental(new_dags, existing_vms, system_vcpus, mode_level=1):
    """
    Algorithm 1: Dynamic Programming approach.
    """
    all_tasks_sequence = []

    for dag in new_dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)
        priority_order = calculate_upward_rank(dag)

        freq_index = min(mode_level, len(dag.frequencies)) - 1
        freq = dag.frequencies[freq_index]
        current_period = 1.0 / freq
        current_deadline = dag.deadline

        for task_id in priority_order:
            job = [dag.dag_id, current_period, dag.tasks[task_id - 1], current_deadline, task_id]
            all_tasks_sequence.append(job)

    current_vms = deepcopy(existing_vms)
    used_cores = sum(vm[-1][-1] for vm in current_vms) if current_vms else 0

    for newjob in all_tasks_sequence:
        best_vm_idx, best_insert_pos = -1, -1
        min_rt = float('inf')
        scheduled_via_merge = False

        # Case 2: Try existing VMs
        if current_vms:
            for k in range(1, len(current_vms) + 1):
                rt_new, ins_pos = responseTimeMergeFuc(current_vms, newjob, k)
                if rt_new <= newjob[3] and rt_new < min_rt:
                    min_rt = rt_new
                    best_vm_idx = k - 1
                    best_insert_pos = ins_pos
                    scheduled_via_merge = True

        # Case 1: Try new VM
        best_sep_cores, best_sep_rt = -1, float('inf')
        remaining_cores = system_vcpus - used_cores
        max_try = min(remaining_cores, 20)

        if max_try > 0:
            for c in range(1, max_try + 1):
                rt_sep = responseTimeSepFuc(current_vms, newjob, c)
                if rt_sep <= newjob[3]:
                    best_sep_cores = c
                    best_sep_rt = rt_sep
                    break

        # State-Transition (Eq. 7)
        if scheduled_via_merge and (best_sep_cores == -1 or min_rt <= best_sep_rt):
            target_vm = current_vms[best_vm_idx]
            resource_vm = target_vm[-1][-1]
            job_with_res = newjob + [resource_vm]
            if best_insert_pos >= len(target_vm):
                target_vm.append(job_with_res)
            else:
                target_vm.insert(best_insert_pos, job_with_res)
        elif best_sep_cores != -1:
            job_with_res = newjob + [best_sep_cores]
            current_vms.append([job_with_res])
            used_cores += best_sep_cores
        else:
            return None

    return current_vms


def run_mixed_criticality_algorithm(dags, system_vcpus):
    """
    Algorithm 2: Finding Mixed-Criticality Schedule.
    Only schedule NEW DAGs at each mode level (not re-schedule all).
    """
    g_sets = {1: [], 2: [], 3: [], 4: []}
    for d in dags:
        g_sets[d.criticality].append(d)

    current_schedule = []

    for mode in [4, 3, 2, 1]:
        new_dags = g_sets[mode]
        if not new_dags:
            continue

        print(f">>> Level-{mode}: adding {len(new_dags)} DAGs to {len(current_schedule)} VMs...")

        s_mode = solve_allocation_incremental(
            new_dags, current_schedule, system_vcpus, mode_level=mode
        )

        if s_mode is None:
            print(f"    [!] Failed at Mode {mode}")
            return None

        current_schedule = s_mode
        total_cores = sum(vm[-1][-1] for vm in current_schedule)
        print(f"    OK: {len(current_schedule)} VMs, {total_cores} cores.")

    return current_schedule


if __name__ == "__main__":
    random.seed(42)
    dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
    final_vms = run_mixed_criticality_algorithm(dags, system_vcpus=150)

    if final_vms:
        print("\n=== SUCCESS ===")
        total = sum(vm[-1][-1] for vm in final_vms)
        for i, vm in enumerate(final_vms):
            print(f"  VM {i+1} ({vm[-1][-1]} cores): {len(vm)} tasks")
        print(f"Total: {total}/150 vCPUs")
    else:
        print("\n=== FAILED ===")
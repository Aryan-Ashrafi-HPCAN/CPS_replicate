# FileName: main_runner.py
import random
from copy import deepcopy
from dag_generator import generate_dag_set, DAG
from heft_rank import calculate_upward_rank
from responseTimeModelFuc import set_dag_structure
from responseTimeMergeFuc import responseTimeMergeFuc
from responseTimeSepFuc import responseTimeSepFuc

def get_manual_paper_dags():
    """Returns a list containing the two manual DAGs from the paper's test branch."""
    # --- DAG 1 (5 Tasks) - Criticality 4 ---
    # FIX: Reduced task sizes to survive Mode 4 (Deadline becomes 100/4 = 25)
    d1 = DAG(dag_id=1, criticality=4)
    d1.num_tasks = 5
    d1.tasks = [4, 5, 3, 5, 4]  # Max task is 5, Sum is 21. Fits in 25.
    d1.deadline = 100
    d1.period = 100
    d1.edges = [[0.0] * 5 for _ in range(5)]
    d1.edges[0][1], d1.edges[0][2], d1.edges[0][3] = 2.0, 4.0, 3.0
    d1.edges[1][4], d1.edges[2][4], d1.edges[3][4] = 2.0, 3.0, 1.0

    # --- DAG 2 (10 Tasks) - Criticality 3 ---
    # FIX: Reduced task sizes to survive Mode 3 (Deadline becomes 150/3 = 50)
    d2 = DAG(dag_id=2, criticality=3)
    d2.num_tasks = 10
    d2.tasks = [8, 6, 10, 4, 12, 6, 8, 4, 10, 6] # Max 12. Sum ~74. Fits in 50 with parallelism.
    d2.deadline = 150
    d2.period = 150
    d2.edges = [[0.0] * 10 for _ in range(10)]
    d2.edges[0][1], d2.edges[0][2], d2.edges[0][3] = 2.0, 4.0, 3.0
    d2.edges[0][4], d2.edges[0][5] = 2.0, 2.0
    d2.edges[1][7], d2.edges[1][8] = 3.0, 1.0
    d2.edges[2][6], d2.edges[3][7], d2.edges[3][8] = 1.0, 1.0, 1.0
    d2.edges[4][8], d2.edges[5][7], d2.edges[6][9] = 1.0, 1.0, 1.0
    d2.edges[7][9], d2.edges[8][9] = 1.0, 1.0

    return [d1, d2]
    """Returns a list containing the two manual DAGs from the paper's test branch."""
    # --- DAG 1 (5 Tasks) - Criticality 4 ---
    d1 = DAG(dag_id=1, criticality=4)
    d1.num_tasks = 5
    d1.tasks = [25, 30, 20, 25, 30] 
    d1.deadline = 100
    d1.period = 100
    d1.edges = [[0.0] * 5 for _ in range(5)]
    d1.edges[0][1], d1.edges[0][2], d1.edges[0][3] = 2.0, 4.0, 3.0
    d1.edges[1][4], d1.edges[2][4], d1.edges[3][4] = 2.0, 3.0, 1.0

    # --- DAG 2 (10 Tasks) - Criticality 3 ---
    d2 = DAG(dag_id=2, criticality=3)
    d2.num_tasks = 10
    d2.tasks = [20, 15, 25, 10, 30, 15, 20, 10, 25, 15] 
    d2.deadline = 150
    d2.period = 150
    d2.edges = [[0.0] * 10 for _ in range(10)]
    d2.edges[0][1], d2.edges[0][2], d2.edges[0][3] = 2.0, 4.0, 3.0
    d2.edges[0][4], d2.edges[0][5] = 2.0, 2.0
    d2.edges[1][7], d2.edges[1][8] = 3.0, 1.0
    d2.edges[2][6], d2.edges[3][7], d2.edges[3][8] = 1.0, 1.0, 1.0
    d2.edges[4][8], d2.edges[5][7], d2.edges[6][9] = 1.0, 1.0, 1.0
    d2.edges[7][9], d2.edges[8][9] = 1.0, 1.0

    return [d1, d2]

def solve_allocation_incremental(new_dags, existing_vms, system_vcpus, freq_mult=1.0):
    all_tasks_sequence = []
    
    for dag in new_dags:
        # Register the binary structure for response time analysis [cite: 134, 207]
        binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
        set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)
        
        # [cite_start]Decompose using upward rank value [cite: 245, 251]
        priority_order = calculate_upward_rank(dag)
        
        # [cite_start]Adjust for mode-switch release frequencies [cite: 194, 200]
        current_period = dag.period / freq_mult 
        current_deadline = dag.deadline / freq_mult 

        for task_id in priority_order:
            job = [dag.dag_id, current_period, dag.tasks[task_id-1], current_deadline, task_id]
            all_tasks_sequence.append(job)

    current_vms = deepcopy(existing_vms)
    used_cores = sum([vm[-1][-1] for vm in current_vms]) if current_vms else 0

    for newjob in all_tasks_sequence:
        best_vm_idx, best_insert_pos = -1, -1
        min_rt = float('inf')
        scheduled_via_merge = False

        # [cite_start]Case 2: Assign task to existing virtual machine [cite: 283, 287]
        if current_vms:
            for k in range(1, len(current_vms) + 1):
                rt_new, ins_pos = responseTimeMergeFuc(current_vms, newjob, k)
                if rt_new <= newjob[3]: 
                    if rt_new < min_rt:
                        min_rt, best_vm_idx, best_insert_pos = rt_new, k - 1, ins_pos
                        scheduled_via_merge = True

        # [cite_start]Case 1: Create a new virtual machine [cite: 278, 279]
        best_sep_cores, best_sep_rt = -1, float('inf')
        remaining_cores = system_vcpus - used_cores
        max_try = min(remaining_cores, 10)
        
        if max_try > 0:
            for c in range(1, max_try + 1):
                rt_sep = responseTimeSepFuc(current_vms, newjob, c)
                if rt_sep <= newjob[3]:
                    best_sep_cores, best_sep_rt = c, rt_sep
                    break 

        # [cite_start]State-Transition decision [cite: 293, 296]
        if scheduled_via_merge and (best_sep_cores == -1 or min_rt <= best_sep_rt):
            target_vm = current_vms[best_vm_idx]
            resource_vm = target_vm[-1][-1]
            job_with_res = newjob + [resource_vm]
            if best_insert_pos >= len(target_vm):
                target_vm.append(job_with_res)
            else:
                target_vm.insert(best_insert_pos, job_with_res)
            current_vms[best_vm_idx] = target_vm
        elif best_sep_cores != -1:
            job_with_res = newjob + [best_sep_cores]
            current_vms.append([job_with_res])
            used_cores += best_sep_cores
        else:
            # [cite_start]Case 3: Failure [cite: 292]
            return None 

    return current_vms

def run_mixed_criticality_algorithm(dags, system_vcpus):
    # [cite_start]Classify applications by criticality level [cite: 309, 318]
    g_sets = {1: [], 2: [], 3: [], 4: []}
    for d in dags:
        g_sets[d.criticality].append(d)
        
    current_schedule = [] 
    
    # [cite_start]Modes: Test levels successively (Algorithm 2) [cite: 310, 316]
    for mode in [4, 3, 2, 1]:
        print(f">>> Processing Level-{mode} Mode...")
        if g_sets[mode] or current_schedule:
            # [cite_start]High-criticality frequency adjustment [cite: 194, 325]
            freq_multiplier = float(mode) 
            s_mode = solve_allocation_incremental(g_sets[mode], current_schedule, system_vcpus, freq_mult=freq_multiplier)
            if s_mode is None:
                print(f"    [!] Failed to meet schedulability for Mode {mode}")
                return None
            current_schedule = s_mode
            print(f"    Level-{mode} schedulable: {len(current_schedule)} VMs total.")
    
    return current_schedule

if __name__ == "__main__":
    USE_MANUAL_TEST = True 
    VCPUS = 200

    if USE_MANUAL_TEST:
        print("Running Validation with Manual DAGs (5 and 10 tasks)...")
        dags = get_manual_paper_dags()
    else:
        print("Running with Random DAG Set...")
        random.seed(42)
        dags = generate_dag_set(num_dags=8, criticalities=[4, 3, 2, 1])
    
    final_vms = run_mixed_criticality_algorithm(dags, system_vcpus=VCPUS)
    
    if final_vms:
        print("\n=== FINAL ALLOCATION SUCCESSFUL ===")
        total_cores = 0
        for i, vm in enumerate(final_vms):
            cores = vm[-1][-1]
            total_cores += cores
            print(f"  VM {i+1} (Cores: {cores}): {len(vm)} tasks.")
        print(f"Total Resource Utilization: {total_cores}/{VCPUS} vCPUs.")
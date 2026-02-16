# FileName: main_runner.py
import random
from copy import deepcopy
from dag_generator import generate_dag_set
from heft_rank import calculate_upward_rank
from responseTimeModelFuc import set_dag_structure
from responseTimeMergeFuc import responseTimeMergeFuc
from responseTimeSepFuc import responseTimeSepFuc

def solve_allocation_incremental(new_dags, existing_vms, system_vcpus, freq_mult=1.0):
    # 1. Pre-process NEW DAGs
    all_tasks_sequence = []
    
    for dag in new_dags:
        binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
        set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)
        
        priority_order = calculate_upward_rank(dag)
        
        current_period = dag.period / freq_mult 
        current_deadline = dag.deadline / freq_mult 

        for task_id in priority_order:
            job = [
                dag.dag_id,
                current_period,
                dag.tasks[task_id-1],
                current_deadline,
                task_id 
            ]
            all_tasks_sequence.append(job)

    current_vms = deepcopy(existing_vms)
    used_cores = sum([vm[-1][-1] for vm in current_vms]) if current_vms else 0

    for newjob in all_tasks_sequence:
        best_vm_idx = -1
        best_insert_pos = -1
        min_rt = float('inf')
        scheduled_via_merge = False

        # Try MERGE with EXISTING VMs
        if current_vms:
            for k in range(1, len(current_vms) + 1):
                rt_new, ins_pos = responseTimeMergeFuc(current_vms, newjob, k)
                if rt_new <= newjob[3]: 
                    if rt_new < min_rt:
                        min_rt = rt_new
                        best_vm_idx = k - 1
                        best_insert_pos = ins_pos
                        scheduled_via_merge = True

        # Try SEPARATE (New VM) - FIX: Iterate core counts
        best_sep_cores = -1
        best_sep_rt = float('inf')
        
        remaining_cores = system_vcpus - used_cores
        # We try adding a VM with c cores (1 to 10 or remaining)
        max_try = min(remaining_cores, 10)
        
        if max_try > 0:
            for c in range(1, max_try + 1):
                rt_sep = responseTimeSepFuc(current_vms, newjob, c)
                if rt_sep <= newjob[3]:
                    # Found feasible core count
                    best_sep_cores = c
                    best_sep_rt = rt_sep
                    break # Pick smallest valid core count to save resources

        # Decision: Merge vs Separate
        # If Merge is valid and (Separate is invalid OR Merge is faster/same), pick Merge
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
            # Create New VM
            job_with_res = newjob + [best_sep_cores]
            current_vms.append([job_with_res])
            used_cores += best_sep_cores
            
        else:
            print(f"  [X] Failed to schedule Task {newjob[4]} of DAG {newjob[0]} (Crit: {newjob[0] in [d.dag_id for d in new_dags] and new_dags[0].criticality or '?'})")
            return None 

    return current_vms

def run_mixed_criticality_algorithm(dags, system_vcpus):
    print("\n=== Algorithm 2: Mixed-Criticality Scheduling ===")
    
    g_sets = {1: [], 2: [], 3: [], 4: []}
    for d in dags:
        g_sets[d.criticality].append(d)
        
    current_schedule = [] 
    
    # Mode 4
    print(">>> Mode 4 (Scheduling G4)...")
    if g_sets[4]:
        s_l4 = solve_allocation_incremental(g_sets[4], [], system_vcpus, freq_mult=4.0)
        if s_l4 is None: return
        current_schedule = s_l4
        print(f"    S_L4: {len(current_schedule)} VMs created.")
    else:
        print("    No G4 DAGs.")

    # Mode 3
    print(">>> Mode 3 (Adding G3)...")
    if g_sets[3]:
        s_l3 = solve_allocation_incremental(g_sets[3], current_schedule, system_vcpus, freq_mult=3.0)
        if s_l3 is None: return
        current_schedule = s_l3
        print(f"    S_L3: {len(current_schedule)} VMs total.")
    else:
        print("    No G3 DAGs.")

    # Mode 2
    print(">>> Mode 2 (Adding G2)...")
    if g_sets[2]:
        s_l2 = solve_allocation_incremental(g_sets[2], current_schedule, system_vcpus, freq_mult=2.0)
        if s_l2 is None: return
        current_schedule = s_l2
        print(f"    S_L2: {len(current_schedule)} VMs total.")
    else:
        print("    No G2 DAGs.")

    # Mode 1
    print(">>> Mode 1 (Adding G1)...")
    if g_sets[1]:
        s_l1 = solve_allocation_incremental(g_sets[1], current_schedule, system_vcpus, freq_mult=1.0)
        if s_l1 is None: return
        current_schedule = s_l1
        print(f"    S_L1: {len(current_schedule)} VMs total.")
    else:
        print("    No G1 DAGs.")
    
    print("\n>>> Final Mixed-Criticality Schedule (S_L1) Ready!")
    return current_schedule

if __name__ == "__main__":
    random.seed(42)
    print("Generating Mixed-Criticality DAGs...")
    dags = generate_dag_set(num_dags=8, criticalities=[4, 3, 2, 1])
    
    final_vms = run_mixed_criticality_algorithm(dags, system_vcpus=200) # Increased system vcpus to be safe
    
    if final_vms:
        print("\nFinal VM Allocation Details:")
        total_cores = 0
        for i, vm in enumerate(final_vms):
            cores = vm[-1][-1]
            total_cores += cores
            print(f"  VM {i+1} (Cores: {cores}): {len(vm)} tasks.")
        print(f"Total Cores Used: {total_cores}")
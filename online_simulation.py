# FileName: online_simulation.py
import math
import random
from copy import deepcopy

# Import modules created in previous steps
from dag_generator import generate_dag_set
from main_runner import run_mixed_criticality_algorithm
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc

def get_traffic_factor(hour):
    """
    Simulates traffic flow (bell curve) similar to Fig. 1 in the paper.
    Peak at hour 12-14, Low at night.
    Returns a multiplier for frequency (1.0 to 4.0).
    """
    # Simple bell curve approximation centered at 14:00
    peak = 14
    sigma = 4
    base_load = 0.25 # Night time load
    
    # Gaussian function
    factor = math.exp(-((hour - peak)**2) / (2 * sigma**2))
    
    # Scale to [0.25, 4.0] roughly
    traffic = base_load + (4.0 - base_load) * factor
    return traffic

def check_system_schedulability(vms, all_dags_map):
    """
    Checks if ALL DAGs in the current VM configuration meet their deadlines.
    Returns: (True, None) if safe.
    Returns: (False, failed_dag_id) if a deadline is missed.
    """
    # Identify all DAGs currently present in the VMs
    present_dag_ids = set()
    for vm in vms:
        for task in vm:
            present_dag_ids.add(task[0]) # task[0] is dag_id

    for dag_id in present_dag_ids:
        # Check deadline for this DAG
        # Logic adapted from responseTimeCheckFuc
        
        exec_priority_array = []
        deadline = None
        
        # Gather execution times for tasks of this DAG
        for vm_idx, vm in enumerate(vms, start=1):
            for j, task in enumerate(vm, start=1):
                if task[0] == dag_id:
                    deadline = task[3] # Deadline is stored in task
                    priority = task[-2] # Priority/ID
                    
                    # Calculate Response Time (Interference) on this VM
                    # updateVMfuc filters the VM to isolate current job context
                    vm_update = updateVMfuc(vm, dag_id, j)
                    
                    # executionTimeFuc calculates WCRT of task on this VM (Local Response Time)
                    # It includes interference from other tasks on same VM
                    exec_time_j = executionTimeFuc(vm_update, dag_id)
                    
                    exec_priority_array.append([exec_time_j, priority, vm_idx])

        if not exec_priority_array:
            continue

        # Global Response Time (Makespan of DAG)
        makespan = responseTimeModelFuc(exec_priority_array, dag_id)
        
        if makespan > deadline:
            return False, dag_id

    return True, None

def algorithm_3_online_management(static_schedule, dags, system_vcpus):
    """
    Replicates Algorithm 3: Online Management by Frequency Prediction.
    """
    print("\n=== Algorithm 3: Online Simulation (24 Hours) ===")
    
    # Convert list of dags to map for easy lookup
    dags_map = {d.dag_id: d for d in dags}
    
    # Statistics
    stats_abandoned = []
    
    # Simulate 24 hours
    for t in range(24):
        traffic_mult = get_traffic_factor(t)
        current_freq_scale = traffic_mult 
        
        print(f"Hour {t:02d}:00 | Traffic Load: {traffic_mult:.2f}x")
        
        # 1. Update Frequencies (Periods) in Schedule
        # We start with the BASE static schedule (S_L1) every hour
        current_vms = deepcopy(static_schedule)
        
        # Update periods for all tasks in all VMs based on traffic
        # Higher Traffic = Higher Freq = Lower Period
        for vm in current_vms:
            for task in vm:
                dag = dags_map[task[0]]
                # Original period was set in S_L1 (Mode 1 freq).
                # New Period = Base_Period / traffic_mult
                # (Assuming S_L1 was built on base freq)
                base_period = dag.period # This is the period at freq=1
                task[1] = base_period / traffic_mult # Update period (r[1])
                task[3] = dag.deadline / traffic_mult # Update deadline strictly? 
                # Note: Paper usually keeps relative deadline same or scales it. 
                # Let's scale deadline to make it challenging/realistic.

        # 2. Check Schedulability & Abandon Low Criticality
        abandoned_count = 0
        active_dag_ids = set(d.dag_id for d in dags)
        
        while True:
            is_schedulable, failed_dag_id = check_system_schedulability(current_vms, dags_map)
            
            if is_schedulable:
                break
            
            # System Overloaded! Find Lowest Criticality DAG to Abandon
            # We look at ALL active DAGs, find the one with min criticality
            
            min_crit = 5 # Max is 4
            candidate_to_drop = -1
            
            # Identify DAGs currently in the VMs
            current_ids_in_vms = set()
            for vm in current_vms:
                for task in vm:
                    current_ids_in_vms.add(task[0])
            
            if not current_ids_in_vms:
                break # Empty
                
            # Find lowest crit among PRESENT DAGs
            for did in current_ids_in_vms:
                crit = dags_map[did].criticality
                if crit < min_crit:
                    min_crit = crit
                    candidate_to_drop = did
                elif crit == min_crit:
                    # Tie-breaker: Pick the one that failed (heuristic) or random
                    if did == failed_dag_id:
                        candidate_to_drop = did
            
            if candidate_to_drop != -1:
                # Abandon: Remove all tasks of this DAG from VMs
                # print(f"  -> Abandoning DAG {candidate_to_drop} (Crit: {min_crit})")
                abandoned_count += 1
                
                new_vms_clean = []
                for vm in current_vms:
                    # Filter out tasks of dropped DAG
                    clean_vm = [task for task in vm if task[0] != candidate_to_drop]
                    if clean_vm: # Only keep VM if not empty
                        # VM resource is at the end of the list in original structure, 
                        # but clean_vm list comprehension removes it if we are not careful.
                        # The structure is [Task1, Task2, ..., [Resource]]?
                        # Wait, structure in main_runner: [Job..., Resource] is NOT separate.
                        # Job itself has resource at the end?
                        # In responseTimeMerge/Sep: "job_VM = job_VM + [newjob + [resource]]"
                        # So each row in VM is a task. The last element of task list is resource?
                        # No, main_runner structure: 
                        # VM is a list of tasks. 
                        # Each task is [id, period, load, deadline, prio, resource].
                        # So we just filter rows.
                        new_vms_clean.append(clean_vm)
                current_vms = new_vms_clean
            else:
                print("  -> Critical Failure: Cannot abandon any more (High Crit Fail).")
                break
        
        stats_abandoned.append(abandoned_count)
        print(f"  -> Status: Stable. Abandoned Apps: {abandoned_count}")

    print("\n=== Simulation Finished ===")
    print("Hourly Abandoned Counts (Replicating Fig 7):")
    print(stats_abandoned)

if __name__ == "__main__":
    # 1. Generate Static Schedule first (Re-using logic from main_runner)
    print("Initializing Static Schedule...")
    dags = generate_dag_set(num_dags=15, criticalities=[4, 3, 2, 1])
    
    # Ensure set_dag_structure is called for all dags
    for dag in dags:
        binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
        set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)

    # Run Algorithm 2 to get S_L1
    static_vms = run_mixed_criticality_algorithm(dags, system_vcpus=200)
    
    if static_vms:
        # 2. Run Algorithm 3
        algorithm_3_online_management(static_vms, dags, system_vcpus=200)
    else:
        print("Static scheduling failed, cannot run online simulation.")
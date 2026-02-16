# FileName: responseTimeModelFuc.py

# Global database to store DAG structures: {dag_id: {'n': num_tasks, 'edges': matrix}}
# This will be populated by the main script.
DAG_DB = {}

def set_dag_structure(dag_id, num_tasks, edges_matrix):
    """Stores the structure of a DAG to be used by the model function."""
    DAG_DB[dag_id] = {
        'n': num_tasks,
        'edges': edges_matrix
    }

def responseTimeModelFuc(exec_priority_array, DAG_id):
    if len(exec_priority_array) == 0:
        return 0.0

    # Retrieve DAG structure from global DB
    if DAG_id not in DAG_DB:
        # Fallback for legacy/testing if DAG_id is not in DB (e.g. for simple tests)
        # Defaults to the hardcoded graph from previous version if needed, or raises error
        # For this replication, we assume it's always set.
        raise ValueError(f"DAG_id {DAG_id} structure not found in DAG_DB. Call set_dag_structure first.")

    dag_struct = DAG_DB[DAG_id]
    n = dag_struct['n']
    DAG_edge = dag_struct['edges']

    # Initialize feasible times
    max_vm = 0
    for r in exec_priority_array:
        if int(r[-1]) > max_vm:
            max_vm = int(r[-1])
    
    feasibleTime_vm = [0.0] * (max_vm + 1)
    
    # Track finish times of tasks within the DAG to handle dependencies
    # Initialize with 0.0. Indices 0..n-1 used if priority is 1-based index
    task_finish_times = [0.0] * (n + 1)

    # Sort tasks by priority (assuming input priority is effectively the execution order/ID)
    exec_priority_array = sorted(exec_priority_array, key=lambda x: x[1])

    # DAG_edge is n x n matrix. DAG_edge[u][v] = 1 means u -> v
    # Rows are predecessors, Cols are successors.
    
    final_makespan = 0.0

    for i, row in enumerate(exec_priority_array, start=1):
        exec_time, priority, vm_index = row
        priority = int(priority)
        vm_index = int(vm_index)

        # Find max finish time of all predecessors of 'priority' (current task)
        # Predecessors 'p' are those where DAG_edge[p-1][priority-1] == 1
        max_pred_finish = 0.0
        for p in range(1, n + 1):
            if DAG_edge[p-1][priority-1] == 1:
                if task_finish_times[p] > max_pred_finish:
                    max_pred_finish = task_finish_times[p]

        # Start time is max of VM availability and Predecessors completion
        start_time = max(feasibleTime_vm[vm_index], max_pred_finish)
        finishTime_i = start_time + exec_time

        # Update state
        feasibleTime_vm[vm_index] = finishTime_i
        task_finish_times[priority] = finishTime_i
        
        if finishTime_i > final_makespan:
            final_makespan = finishTime_i

    return final_makespan
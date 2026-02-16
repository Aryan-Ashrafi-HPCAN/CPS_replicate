# FileName: heft_rank.py

def calculate_upward_rank(dag):
    """
    Calculates rank_u for all tasks in the DAG object.
    rank_u(i) = w_i + max(c_ij + rank_u(j))
    Returns a list of task indices sorted by rank (highest first).
    """
    n = dag.num_tasks
    ranks = [0.0] * n
    
    # Calculate backwards from last task to first
    for i in range(n - 1, -1, -1):
        w_i = dag.tasks[i]
        max_succ = 0.0
        
        for j in range(i + 1, n):
            if dag.edges[i][j] > 0: # If edge exists
                c_ij = dag.edges[i][j]
                val = c_ij + ranks[j]
                if val > max_succ:
                    max_succ = val
        
        ranks[i] = w_i + max_succ
        
    # Create a list of (task_index_1_based, rank_value)
    # Tasks in paper are 1-indexed
    task_ranks = []
    for i in range(n):
        task_ranks.append((i + 1, ranks[i]))
        
    # Sort by rank descending
    task_ranks.sort(key=lambda x: x[1], reverse=True)
    
    # Extract just the task IDs
    sorted_task_ids = [t[0] for t in task_ranks]
    
    return sorted_task_ids
# FileName: heft_rank.py

def calculate_upward_rank(dag):
    """
    Calculates rank_u for all tasks in the DAG object.
    rank_u(i) = w_i + max(c_ij + rank_u(j))
    where c_ij is the communication cost (edge_weights), not the binary edge.
    Returns a list of task indices (1-based) sorted by rank (highest first).
    """
    n = dag.num_tasks
    ranks = [0.0] * n

    for i in range(n - 1, -1, -1):
        w_i = dag.tasks[i]
        max_succ = 0.0

        for j in range(i + 1, n):
            if dag.edges[i][j] > 0:  # Binary edge exists
                c_ij = dag.edge_weights[i][j]  # Use actual communication cost
                val = c_ij + ranks[j]
                if val > max_succ:
                    max_succ = val

        ranks[i] = w_i + max_succ

    task_ranks = [(i + 1, ranks[i]) for i in range(n)]
    task_ranks.sort(key=lambda x: x[1], reverse=True)

    return [t[0] for t in task_ranks]
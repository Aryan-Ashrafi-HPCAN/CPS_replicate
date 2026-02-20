# FileName: responseTimeModelFuc.py
# Faithful replication of the original MATLAB responseTimeModelFuc.m

DAG_DB = {}


def set_dag_structure(dag_id, num_tasks, edges_matrix, edge_weights_matrix=None):
    """Stores DAG structure for use by the model function."""
    DAG_DB[dag_id] = {
        'n': num_tasks,
        'edges': edges_matrix,
        'edge_weights': edge_weights_matrix if edge_weights_matrix else [[0.0] * num_tasks for _ in range(num_tasks)]
    }


def responseTimeModelFuc(exec_priority_array, DAG_id):
    """
    Faithful Python replication of the original MATLAB responseTimeModelFuc.m

    The MATLAB code uses a multiplication trick on the DAG_edge matrix:
    - DAG_edge starts as a binary adjacency matrix
    - When task p finishes at finishTime, the entire row p is multiplied by finishTime
    - This propagates finish times to all successors through the matrix
    - max(DAG_edge(:, task)) gives the max predecessor finish time
    - Response time = max(max(DAG_edge))
    """
    if not exec_priority_array:
        return 0.0

    if DAG_id not in DAG_DB:
        raise ValueError(f"DAG_id {DAG_id} not in DAG_DB. Call set_dag_structure first.")

    dag_struct = DAG_DB[DAG_id]
    n = dag_struct['n']
    edges = dag_struct['edges']

    # Build DAG_edge as a float matrix (copy of binary edges)
    DAG_edge = [[float(edges[i][j]) for j in range(n)] for i in range(n)]

    # feasibleTime_vm: dict to handle sparse VM indices
    feasibleTime_vm = {}

    # Sort by priority (task_id) ascending — matches MATLAB sort
    sorted_array = sorted(exec_priority_array, key=lambda x: x[1])

    for idx, row in enumerate(sorted_array):
        exec_time = row[0]
        priority = int(row[1])  # 1-based task ID
        vm_index = int(row[2])

        # max(DAG_edge(:, priority)) — max of column (priority-1) in DAG_edge
        max_pred = 0.0
        for p in range(n):
            if DAG_edge[p][priority - 1] > max_pred:
                max_pred = DAG_edge[p][priority - 1]

        # finishTime_i = max(feasibleTime_vm(vm_index), max(DAG_edge(:,priority))) + exec_time
        vm_avail = feasibleTime_vm.get(vm_index, 0.0)
        finishTime_i = max(vm_avail, max_pred) + exec_time

        # Update DAG_edge
        if idx == len(sorted_array) - 1:
            # Last task: DAG_edge(priority, end) = finishTime_i
            DAG_edge[priority - 1][n - 1] = finishTime_i
        else:
            # DAG_edge(priority,:) = DAG_edge(priority,:) * finishTime_i
            for j in range(n):
                DAG_edge[priority - 1][j] = DAG_edge[priority - 1][j] * finishTime_i

        # Update VM availability
        feasibleTime_vm[vm_index] = finishTime_i

    # responseTime = max(max(DAG_edge))
    response_time = 0.0
    for i in range(n):
        for j in range(n):
            if DAG_edge[i][j] > response_time:
                response_time = DAG_edge[i][j]

    return response_time
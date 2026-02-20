# File: m1_scheduler.py
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc


def check_m1_schedulability(dags, system_vcpus):
    """
    M1 baseline: ALL tasks from ALL DAGs go into ONE big VM
    with the FULL system_vcpus resource.
    """
    big_vm = []

    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)
        for t_idx, load in enumerate(dag.tasks, start=1):
            row = [dag.dag_id, dag.period, load, dag.deadline, t_idx, system_vcpus]
            big_vm.append(row)

    # Check each DAG
    for dag in dags:
        dag_id = dag.dag_id
        deadline = dag.deadline
        exec_priority_array = []

        for j, row in enumerate(big_vm, start=1):
            if row[0] == dag_id:
                vm_update = updateVMfuc(big_vm, dag_id, j)
                exec_time = executionTimeFuc(vm_update, dag_id)
                exec_priority_array.append([exec_time, row[4], 1])

        if not exec_priority_array:
            continue

        makespan = responseTimeModelFuc(exec_priority_array, dag_id)
        if makespan > deadline:
            return False

    return True
# File: m1_scheduler.py

from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc


def build_m1_single_vm(dags, system_vcpus):
    """
    M1 baseline: put ALL tasks from ALL DAGs into ONE big VM with 'system_vcpus' cores.
    VM task row format:
        [DAG_id, Period, Load, Deadline, Priority, Resource]
    """
    big_vm = []

    # Register DAG structures and flatten tasks
    for dag in dags:
        binary_edges = [
            [1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)]
            for i in range(dag.num_tasks)
        ]
        set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)

        # Add tasks from this DAG
        # Priority: use local task index (1..n). This matches your responseTimeModelFuc usage.
        for t_idx, load in enumerate(dag.tasks, start=1):
            row = [dag.dag_id, dag.period, load, dag.deadline, t_idx, system_vcpus]
            big_vm.append(row)

    # One VM only
    return [big_vm]


def check_m1_schedulability(dags, system_vcpus):
    """
    Returns True if ALL DAGs meet deadlines under M1 single-VM interference, else False.
    """
    vms = build_m1_single_vm(dags, system_vcpus)
    big_vm = vms[0]

    # For each DAG: compute exec_priority_array for its tasks under interference in the big VM
    for dag in dags:
        dag_id = dag.dag_id
        deadline = dag.deadline

        exec_priority_array = []

        # Collect WCRT for each task of this DAG inside the big VM
        for j, row in enumerate(big_vm, start=1):
            if row[0] == dag_id:
                # updateVMfuc keeps all non-this-DAG tasks + the current task
                vm_update = updateVMfuc(big_vm, dag_id, j)
                exec_time = executionTimeFuc(vm_update, dag_id)

                priority = row[-2]  # task_id (1..num_tasks)
                exec_priority_array.append([exec_time, priority, 1])  # vm_index = 1

        if not exec_priority_array:
            # No tasks found (should not happen)
            continue

        makespan = responseTimeModelFuc(exec_priority_array, dag_id)

        if makespan > deadline:
            return False

    return True


def run_m1(dags, system_vcpus, return_schedule=False):
    """
    Convenience wrapper.
    - If return_schedule=False: returns True/False
    - If return_schedule=True: returns (True/False, vms_or_None)
    """
    ok = check_m1_schedulability(dags, system_vcpus)
    if not return_schedule:
        return ok
    return ok, (build_m1_single_vm(dags, system_vcpus) if ok else None)

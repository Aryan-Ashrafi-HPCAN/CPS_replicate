from updateVMfuc import updateVMfuc
from executionTimeFuc import executionTimeFuc
from responseTimeModelFuc import responseTimeModelFuc


def responseTimeCheckFuc(virtualMachinesOfi, DAG_id_check):
    """
    Checks if a specific DAG meets its deadline in the given VM configuration.
    Returns True if schedulable, False otherwise.
    """
    exec_priority_array = []
    deadline = None

    for vm_idx, vm_i in enumerate(virtualMachinesOfi, start=1):
        for j, row in enumerate(vm_i, start=1):
            if row[0] == DAG_id_check:
                deadline = row[3]
                vm_update = updateVMfuc(vm_i, DAG_id_check, j)
                exec_time_j = executionTimeFuc(vm_update, DAG_id_check)
                priority_j = row[4]  # task priority/id
                exec_priority_array.append([exec_time_j, priority_j, vm_idx])

    if deadline is None:
        return True

    responseTime = responseTimeModelFuc(exec_priority_array, DAG_id_check)
    return responseTime <= deadline
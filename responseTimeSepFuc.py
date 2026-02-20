from copy import deepcopy
from updateVMfuc import updateVMfuc
from executionTimeFuc import executionTimeFuc
from responseTimeModelFuc import responseTimeModelFuc


def responseTimeSepFuc(virtualMachines, newjob, k):
    """
    Case 1: Create a NEW virtual machine with k vCPUs for the new task.
    Returns the response time of the DAG after this assignment.
    """
    vms = deepcopy(virtualMachines)
    new_virtualMachine = [newjob + [k]]
    vms.append(new_virtualMachine)

    DAG_id = newjob[0]
    exec_priority_array = []

    for vm_idx, vm_i in enumerate(vms, start=1):
        for j, row in enumerate(vm_i, start=1):
            if row[0] == DAG_id:
                vm_update = updateVMfuc(vm_i, DAG_id, j)
                exec_time_j = executionTimeFuc(vm_update, DAG_id)
                priority_j = row[4]  # Explicit index instead of row[-2]
                exec_priority_array.append([exec_time_j, priority_j, vm_idx])

    return responseTimeModelFuc(exec_priority_array, DAG_id)
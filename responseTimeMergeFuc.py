from copy import deepcopy
from updateVMfuc import updateVMfuc
from executionTimeFuc import executionTimeFuc
from responseTimeCheckFuc import responseTimeCheckFuc
from responseTimeModelFuc import responseTimeModelFuc


def responseTimeMergeFuc(virtualMachines, newjob, k):
    """
    FAITHFUL replication of MATLAB responseTimeMergeFuc.m
    
    CRITICAL: The original MATLAB ACCUMULATES exec_priority_array across
    loop iterations (lines 44-49). It does NOT reset between positions.
    This is the original author's code behavior.
    """
    DAG_id = newjob[0]

    # Build base exec_priority_array from all VMs EXCEPT vm k
    exec_priority_array = []
    for vm_idx, vm_i in enumerate(virtualMachines, start=1):
        if vm_idx == k:
            continue
        for j, row in enumerate(vm_i, start=1):
            if row[0] == DAG_id:
                vm_update = updateVMfuc(vm_i, DAG_id, j)
                exec_time_j = executionTimeFuc(vm_update, DAG_id)
                priority_j = row[4]
                exec_priority_array.append([exec_time_j, priority_j, vm_idx])

    vm_k = virtualMachines[k - 1]

    # Find last position of this DAG in vm_k
    indices = [idx for idx, row in enumerate(vm_k, start=1) if row[0] == DAG_id]
    indexMax = max(indices) if indices else 0

    best_response = float("inf")
    best_insertPosition = -1

    # MATLAB: for position_newjob = indexMax+1:1:size(vm_k,1)+1
    for position_newjob in range(indexMax + 1, len(vm_k) + 2):
        # Build vm_k_temp with newjob inserted
        vm_k_temp = list(vm_k)  # shallow copy
        resource = vm_k[-1][-1]
        insert_at = position_newjob - 1
        vm_k_temp = vm_k[:insert_at] + [newjob + [resource]] + vm_k[insert_at:]

        # Check DAGs with ID < current DAG_id (MATLAB: for i = 1:DAG_id-1)
        pass_DAG = True
        for dag_check in range(1, DAG_id):
            virtualMachinesTemp = list(virtualMachines)
            virtualMachinesTemp[k - 1] = vm_k_temp
            if not responseTimeCheckFuc(virtualMachinesTemp, dag_check):
                pass_DAG = False
                break

        # MATLAB: if pass_DAG — ACCUMULATE into exec_priority_array (no reset!)
        if pass_DAG:
            for j, row in enumerate(vm_k_temp, start=1):
                if row[0] == DAG_id:
                    vm_update = updateVMfuc(vm_k_temp, DAG_id, j)
                    exec_time_j = executionTimeFuc(vm_update, DAG_id)
                    priority_j = row[4]
                    exec_priority_array.append([exec_time_j, priority_j, k])

            responseTimeTemp = responseTimeModelFuc(exec_priority_array, DAG_id)

            if responseTimeTemp < best_response:
                best_response = responseTimeTemp
                best_insertPosition = position_newjob - 1

    return best_response, best_insertPosition
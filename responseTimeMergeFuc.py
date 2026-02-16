from copy import deepcopy
from updateVMfuc import updateVMfuc
from executionTimeFuc import executionTimeFuc
from responseTimeCheckFuc import responseTimeCheckFuc
from responseTimeModelFuc import responseTimeModelFuc

def responseTimeMergeFuc(virtualMachines, newjob, k):
    DAG_id = newjob[0]

    exec_priority_array_base = []
    for vm_idx, vm_i in enumerate(virtualMachines, start=1):
        if vm_idx == k:
            continue
        for j, row in enumerate(vm_i, start=1):
            if row[0] == DAG_id:
                vm_update = updateVMfuc(vm_i, DAG_id, j)
                exec_time_j = executionTimeFuc(vm_update, DAG_id)
                priority_j = row[-2]
                exec_priority_array_base.append([exec_time_j, priority_j, vm_idx])

    vm_k = virtualMachines[k-1]

    indices = [idx for idx, row in enumerate(vm_k, start=1) if row[0] == DAG_id]
    indexMax = max(indices) if indices else 0

    best_response = float("inf")
    best_insertPosition = -1

    for position_newjob in range(indexMax + 1, len(vm_k) + 1 + 1):  # inclusive end

        vm_k_temp = deepcopy(vm_k)
        resource = vm_k[-1][-1] 
        insert_at = position_newjob - 1
        vm_k_temp.insert(insert_at, newjob + [resource])

        pass_DAG = True
        for dag_check in range(1, int(DAG_id)):
            virtualMachinesOfi = deepcopy(virtualMachines)
            virtualMachinesOfi[k-1] = vm_k_temp
            if not responseTimeCheckFuc(virtualMachinesOfi, dag_check):
                pass_DAG = False
                break

        if not pass_DAG:
            continue

        exec_priority_array = deepcopy(exec_priority_array_base)
        for j, row in enumerate(vm_k_temp, start=1):
            if row[0] == DAG_id:
                vm_update = updateVMfuc(vm_k_temp, DAG_id, j)
                exec_time_j = executionTimeFuc(vm_update, DAG_id)
                priority_j = row[-2]
                exec_priority_array.append([exec_time_j, priority_j, k])

        responseTimeTemp = responseTimeModelFuc(exec_priority_array, DAG_id)

        if responseTimeTemp < best_response:
            best_response = responseTimeTemp

            best_insertPosition = position_newjob - 1

    return best_response, best_insertPosition

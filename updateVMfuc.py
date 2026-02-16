def updateVMfuc(vm_i, DAG_id, j):
    vm_update = []
    for idx, row in enumerate(vm_i, start=1):  # MATLAB is 1-indexed
        if row[0] != DAG_id:
            vm_update.append(row)
        else:
            if idx == j:
                vm_update.append(row)
    return vm_update

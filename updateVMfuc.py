def updateVMfuc(vm_i, DAG_id, j):
    """
    Returns a filtered view of the VM containing:
    - ALL tasks from OTHER DAGs (interference sources)
    - Only the ONE task from DAG_id at position j
    """
    vm_update = []
    for idx, row in enumerate(vm_i, start=1):
        if row[0] != DAG_id:
            vm_update.append(row)
        elif idx == j:
            vm_update.append(row)
    return vm_update
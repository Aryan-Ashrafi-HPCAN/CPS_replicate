import math


def executionTimeFuc(vm_update, DAG_id):
    """
    FAITHFUL replication of MATLAB executionTimeFuc.m
    
    The original MATLAB has NO divergence check — it loops until convergence.
    We add a safety limit of 50000 iterations but NO early deadline cutoff
    (the deadline cutoff was making us too conservative vs the original).
    """
    if not vm_update:
        return 0.0

    resource = vm_update[0][-1]
    if resource <= 0:
        return float('inf')

    # find(vm_update(:, 1) == DAG_id)
    position = None
    for i, row in enumerate(vm_update):
        if row[0] == DAG_id:
            position = i
            break
    if position is None:
        raise ValueError(f"DAG_id {DAG_id} not found in vm_update")

    currentJob = vm_update[position]
    job_ahead = vm_update[:position]
    job_lag = vm_update[position + 1:]

    # execMax = max(job_lag(:,3)/job_lag(end,end))
    if not job_lag:
        execMax = 0.0
    else:
        last_resource = job_lag[-1][-1]
        if last_resource <= 0:
            last_resource = resource
        execMax = max(r[2] / last_resource for r in job_lag)

    # No higher-priority tasks
    if not job_ahead:
        return execMax + currentJob[2] / resource

    # Fixed-point iteration (matches MATLAB exactly)
    exec_time_currentJob = currentJob[2] / resource
    reponseTime = exec_time_currentJob

    for _ in range(50000):
        exec_time_ahead = exec_time_currentJob
        for r in job_ahead:
            period_hp = r[1]
            load_hp = r[2]
            if period_hp <= 0:
                return float('inf')
            exec_time_ahead += math.ceil(reponseTime / period_hp) * (load_hp / resource)

        if abs(exec_time_ahead - reponseTime) > 1e-3:
            reponseTime = exec_time_ahead
            # Safety: if way beyond any reasonable deadline, bail
            if reponseTime > 1e6:
                return float('inf')
        else:
            return execMax + exec_time_ahead

    return float('inf')
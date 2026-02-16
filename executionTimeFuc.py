import math

def executionTimeFuc(vm_update, DAG_id):
    resource = vm_update[0][-1]

    # position of DAG_id (first match)
    position = None
    for i, row in enumerate(vm_update):
        if row[0] == DAG_id:
            position = i
            break
    if position is None:
        raise ValueError("DAG_id not found in vm_update")

    currentJob = vm_update[position]
    job_ahead = vm_update[:position]
    job_lag = vm_update[position+1:]
    
    # Extract deadline (Index 3 in the standard job structure)
    current_deadline = currentJob[3]

    # execMax
    if len(job_lag) == 0:
        execMax = 0.0
    else:
        # MATLAB: max(job_lag(:,3)/job_lag(end,end))
        last_resource = job_lag[-1][-1]
        execMax = max(r[2] / last_resource for r in job_lag)

    # No ahead jobs
    if len(job_ahead) == 0:
        return execMax + currentJob[2] / resource

    exec_time_currentJob = currentJob[2] / resource
    reponseTime = exec_time_currentJob

    while True:
        exec_time_ahead = exec_time_currentJob
        for r in job_ahead:
            # MATLAB: ceil(reponseTime/job_ahead(i,2))*job_ahead(i,3)/resource;
            # Safety Check: If reponseTime is already huge/infinite, abort calculation
            if reponseTime > current_deadline:
                 return float('inf')
                 
            exec_time_ahead += math.ceil(reponseTime / r[1]) * (r[2] / resource)

        # Divergence Check: If the new calculated time exceeds the deadline, 
        # the task set is unschedulable. Return infinity to signal failure.
        if exec_time_ahead > current_deadline:
            return float('inf')

        if abs(exec_time_ahead - reponseTime) > 1e-3:
            reponseTime = exec_time_ahead
        else:
            return execMax + exec_time_ahead
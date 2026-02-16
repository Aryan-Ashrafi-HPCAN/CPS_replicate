import math

def responseTimeFuc(job_VM, newjob):
    resource = job_VM[-1][-1]
    job_VM = job_VM + [newjob + [resource]]

    priority_last = job_VM[-1][-2]
    rows = [i for i, r in enumerate(job_VM) if r[-2] == priority_last]

    job_VM_options = []
    for idx in rows:
        job_last = job_VM[idx]
        option = job_VM[:idx] + job_VM[idx+1:] + [job_last]
        job_VM_options.append(option)

    response_times = []
    for opt in job_VM_options:
        rt = opt[-1][1] / resource
        for r in opt[:-1]:
            rt = rt + math.ceil(rt / r[0]) * (r[1] / resource)
        response_times.append(rt)

    return min(response_times) if response_times else float("inf")

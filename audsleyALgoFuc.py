import math

def audsleyALgoFuc(job_VM, newjob):

    resource = job_VM[-1][-1]
    job_VM = job_VM + [newjob + [resource]]

    scheduleFlag = True

    while True:
        found = False
        for i in range(len(job_VM), 0, -1):
            testJob = job_VM[i-1]
            deadline = testJob[2] if len(testJob) > 3 else testJob[3] 
            job_VM_temp = job_VM[:i-1] + job_VM[i:] + [testJob]

            responseTimeTestJob = 0.0
            for r in job_VM_temp:
                responseTimeTestJob += math.ceil(deadline / r[0]) * (r[1] / resource)

            if responseTimeTestJob <= deadline:
                job_VM = job_VM_temp[:-1]
                found = True
                break
            elif i == 1:
                scheduleFlag = False
                found = True
                break

        if not scheduleFlag:
            break
        if len(job_VM) == 0:
            break
        if not found:
            break

    return scheduleFlag

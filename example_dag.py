import random

from responseTimeMergeFuc import responseTimeMergeFuc
from responseTimeSepFuc import responseTimeSepFuc


def main():
    random.seed()

    C_s_1 = 10

    # =========================
    # DAG 1 (first half)
    # =========================
    DAG_load = [10 + random.randint(0, 80) for _ in range(5)]
    DAG_priority = [1, 2, 3, 4, 5]
    DAG_period = 100
    DAG_deadline = 100
    DAG_id = 1

    Assign = {}

    DAG_load_new = [[0.0] * C_s_1 for _ in range(len(DAG_load))]
    for i in range(len(DAG_load)):
        for j in range(1, C_s_1 + 1):
            if j == 1:
                DAG_load_new[i][j - 1] = float(DAG_load[i])
            else:
                lo = (j - 1) * 100
                hi = j * 100
                r = random.randint(lo, hi) / (j * 100)
                DAG_load_new[i][j - 1] = r * DAG_load_new[i][j - 2]

    DAG_load = DAG_load_new  # 2D

    for i in range(1, len(DAG_load) + 1):
        Assign[i] = {}
        for j in range(1, C_s_1 + 1):
            resource = j
            if i == 1:
                Assign[i][j] = [[[DAG_id, DAG_period, DAG_load[i - 1][j - 1], DAG_deadline, DAG_priority[i - 1], resource]]]
            else:
                newjob = [DAG_id, DAG_period, DAG_load[i - 1][j - 1], DAG_deadline, DAG_priority[i - 1]]

                valueTemp = []
                insertPositionTemp = []
                virtualMachines = Assign[i - 1].get(j, [])

                if not virtualMachines:
                    valueMaxMerge = float("inf")
                    indexMerge = None
                    indexPosition = None
                else:
                    for k in range(1, len(virtualMachines) + 1):
                        rt_new, ins_pos = responseTimeMergeFuc(virtualMachines, newjob, k)
                        valueTemp.append(rt_new)
                        insertPositionTemp.append(ins_pos)
                    valueMaxMerge = min(valueTemp)
                    indexMerge = valueTemp.index(valueMaxMerge) + 1 
                    indexPosition = insertPositionTemp[indexMerge - 1]

                valeMaxSep = float("inf")
                resourceAssigned = 0
                for k in range(1, resource):
                    resource_left = resource - k
                    vms_left = Assign[i - 1].get(resource_left, [])
                    if vms_left:
                        rt_new = responseTimeSepFuc(vms_left, newjob, k)
                        if rt_new < valeMaxSep:
                            valeMaxSep = rt_new
                            resourceAssigned = k

                if min(valeMaxSep, valueMaxMerge) > DAG_deadline:
                    Assign[i][j] = []
                elif valeMaxSep >= valueMaxMerge:
                    Assign[i][j] = [[[x for x in row] for row in vm] for vm in Assign[i - 1][j]]
                    job_VM = Assign[i][j][indexMerge - 1]
                    resource_vm = job_VM[-1][-1]
                    insert_at = indexPosition
                    job_VM = job_VM[:insert_at] + [newjob + [resource_vm]] + job_VM[insert_at:]
                    Assign[i][j][indexMerge - 1] = job_VM
                else:
                    Assign[i][j] = [[[x for x in row] for row in vm] for vm in Assign[i - 1][resource - resourceAssigned]]
                    Assign[i][j].append([newjob + [resourceAssigned]])

    print("DAG1 DP finished. Example state Assign[N][C_s_1] has VMs:",
          len(Assign[len(DAG_load)][C_s_1]) if Assign[len(DAG_load)].get(C_s_1) else 0)

    final_vms = Assign[len(DAG_load)][C_s_1]
    print("Number of VMs:", len(final_vms))
    print("VM sizes:", [len(vm) for vm in final_vms])
    print("Final VM content:")
    for vi, vm in enumerate(final_vms, start=1):
        print(f"VM {vi}:")
        for row in vm:
            print("   ", row)

    # =========================
    # DAG 2 (second half)
    # =========================
    # Seed DAG2 starting point from DAG1 DP result at i=5
    Assign2 = {}
    Assign2[5] = {}
    for j in range(1, C_s_1 + 1):
        Assign2[5][j] = [[[x for x in row] for row in vm] for vm in Assign[5].get(j, [])]
        

    DAG2_load = [10 + random.randint(0, 50) for _ in range(10)]
    DAG2_priority = list(range(1, 11))
    DAG2_period = 150
    DAG2_deadline = 150
    DAG2_id = 2

    offset = 5

    for i in range(1, len(DAG2_load) + 1):  # i=1..10
        t = offset + i        # 6..15
        t_prev = offset + i - 1  # 5..14

        Assign2[t] = {}
        for j in range(1, C_s_1 + 1):
            resource = j
            newjob = [DAG2_id, DAG2_period, float(DAG2_load[i - 1]), DAG2_period, DAG2_priority[i - 1]]

            # MERGE case
            valueTemp = []
            insertPositionTemp = []
            virtualMachines = Assign2.get(t_prev, {}).get(j, [])

            if not virtualMachines:
                valueMaxMerge = float("inf")
                indexMerge = None
                indexPosition = None
            else:
                for k in range(1, len(virtualMachines) + 1):
                    rt_new, ins_pos = responseTimeMergeFuc(virtualMachines, newjob, k)
                    valueTemp.append(rt_new)
                    insertPositionTemp.append(ins_pos)
                valueMaxMerge = min(valueTemp)
                indexMerge = valueTemp.index(valueMaxMerge) + 1
                indexPosition = insertPositionTemp[indexMerge - 1]

            valeMaxSep = float("inf")
            resourceAssigned = 0
            for k in range(1, resource):
                resource_left = resource - k
                vms_left = Assign2.get(t_prev, {}).get(resource_left, [])
                if vms_left:
                    rt_new = responseTimeSepFuc(vms_left, newjob, k)
                    if rt_new < valeMaxSep:
                        valeMaxSep = rt_new
                        resourceAssigned = k

            # Final decision
            if min(valeMaxSep, valueMaxMerge) > DAG2_deadline:
                Assign2[t][j] = []
            elif valeMaxSep >= valueMaxMerge:
                # MERGE case

                # First duplicated insert: append newjob
                Assign2[t][j] = [[[x for x in row] for row in vm] for vm in Assign2[t_prev][j]]
                job_VM = Assign2[t][j][indexMerge - 1]
                resource_vm = job_VM[-1][-1]
                job_VM = job_VM + [newjob + [resource_vm]]
                Assign2[t][j][indexMerge - 1] = job_VM

                # Second duplicated insert: insert at indexPosition (overwrites previous copy)
                Assign2[t][j] = [[[x for x in row] for row in vm] for vm in Assign2[t_prev][j]]
                job_VM = Assign2[t][j][indexMerge - 1]
                resource_vm = job_VM[-1][-1]
                insert_at = indexPosition
                job_VM = job_VM[:insert_at] + [newjob + [resource_vm]] + job_VM[insert_at:]
                Assign2[t][j][indexMerge - 1] = job_VM
            else:
                # SPLIT
                Assign2[t][j] = [[[x for x in row] for row in vm] for vm in Assign2[t_prev][resource - resourceAssigned]]
                Assign2[t][j].append([newjob + [resourceAssigned]])

    final2 = Assign2[offset + len(DAG2_load)].get(C_s_1, [])
    print("\nDAG2 DP finished. Example state Assign2[15][10] has VMs:", len(final2) if final2 else 0)

    if final2:
        print("DAG2 Number of VMs:", len(final2))
        print("DAG2 VM sizes:", [len(vm) for vm in final2])
        print("DAG2 Final VM content:")
        for vi, vm in enumerate(final2, start=1):
            print(f"VM {vi}:")
            for row in vm:
                print("   ", row)


if __name__ == "__main__":
    main()

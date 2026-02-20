import random
from copy import deepcopy
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc


def decode_and_build_vms(position, dags, system_vcpus):
    """Decode PSO position -> VM structure."""
    vm_tasks = {}
    task_counter = 0
    for dag in dags:
        freq = dag.frequencies[0]
        period = 1.0 / freq
        for t_idx in range(dag.num_tasks):
            vm_idx = int(position[task_counter]) % system_vcpus
            if vm_idx not in vm_tasks:
                vm_tasks[vm_idx] = []
            vm_tasks[vm_idx].append([dag.dag_id, period, dag.tasks[t_idx], dag.deadline, t_idx + 1])
            task_counter += 1

    active = sorted([k for k in vm_tasks if vm_tasks[k]])
    num_active = len(active)
    if num_active == 0 or num_active > system_vcpus:
        return None

    cores_each = max(1, system_vcpus // num_active)
    return [[row + [cores_each] for row in vm_tasks[k]] for k in active]


def check_feasible(vms, dags):
    """Check all DAGs meet deadlines."""
    if vms is None:
        return False, float('inf')

    total_makespan = 0.0
    for dag in dags:
        dag_id = dag.dag_id
        epa = []
        for vi, vm in enumerate(vms, start=1):
            for j, row in enumerate(vm, start=1):
                if row[0] == dag_id:
                    vm_update = updateVMfuc(vm, dag_id, j)
                    if not vm_update:
                        continue
                    et = executionTimeFuc(vm_update, dag_id)
                    epa.append([et, row[4], vi])
        if not epa:
            return False, float('inf')
        ms = responseTimeModelFuc(epa, dag_id)
        if ms > dag.deadline:
            return False, float('inf')
        total_makespan += ms
    return True, total_makespan


def run_pso_algorithm(dags, system_vcpus, use_m0_init=False, m0_result=None,
                      num_particles=40, iterations=80, allow_early_exit=True):
    """
    PSO scheduler. Paper: 200 particles, 10000 iterations.
    
    allow_early_exit=True  -> for success rate figures (fast)
    allow_early_exit=False -> for timing figures (must run all iterations)
    """
    W, C1, C2 = 0.6, 2.0, 2.0
    total_tasks = sum(d.num_tasks for d in dags)
    max_vms = min(system_vcpus, total_tasks)

    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

    # Encode M0 solution if available
    m0_enc = None
    if use_m0_init and m0_result is not None:
        t2v = {}
        for vi, vm in enumerate(m0_result):
            for row in vm:
                t2v[(row[0], row[4])] = vi % max_vms
        m0_enc = []
        for dag in dags:
            for t in range(dag.num_tasks):
                m0_enc.append(t2v.get((dag.dag_id, t + 1), random.randint(0, max_vms - 1)))

    positions, velocities, pbest_pos, pbest_fit = [], [], [], []
    gbest_pos = [0] * total_tasks
    gbest_fit = float('inf')
    found_feasible = False

    for p in range(num_particles):
        if m0_enc and p < num_particles // 2:
            pos = list(m0_enc)
            if p > 0:
                perturb_rate = 0.05 * p
                for i in range(total_tasks):
                    if random.random() < perturb_rate:
                        pos[i] = random.randint(0, max_vms - 1)
        else:
            n_vms = random.randint(2, max(3, total_tasks // 2))
            pos = [random.randint(0, n_vms - 1) for _ in range(total_tasks)]

        positions.append(pos)
        velocities.append([random.uniform(-1.5, 1.5) for _ in range(total_tasks)])
        pbest_pos.append(list(pos))
        pbest_fit.append(float('inf'))

    for it in range(iterations):
        for p in range(num_particles):
            vms = decode_and_build_vms(positions[p], dags, system_vcpus)
            ok, ms = check_feasible(vms, dags)
            fit = ms if ok else float('inf')

            if fit < pbest_fit[p]:
                pbest_fit[p] = fit
                pbest_pos[p] = list(positions[p])
            if fit < gbest_fit:
                gbest_fit = fit
                gbest_pos = list(positions[p])
                if ok:
                    found_feasible = True

        # Early exit ONLY if allowed (not for timing figures)
        if allow_early_exit and found_feasible:
            return True

        # Velocity/position update
        for p in range(num_particles):
            for i in range(total_tasks):
                r1, r2 = random.random(), random.random()
                velocities[p][i] = (W * velocities[p][i] +
                                    C1 * r1 * (pbest_pos[p][i] - positions[p][i]) +
                                    C2 * r2 * (gbest_pos[i] - positions[p][i]))
                positions[p][i] = int(round(positions[p][i] + velocities[p][i]))
                positions[p][i] = max(0, min(positions[p][i], max_vms - 1))

        # Greedy local search every 3 iterations
        if it % 3 == 0:
            best_candidate = list(pbest_pos[0])
            best_cand_fit = pbest_fit[0]
            for p in range(num_particles):
                if pbest_fit[p] < best_cand_fit:
                    best_candidate = list(pbest_pos[p])
                    best_cand_fit = pbest_fit[p]

            for _ in range(total_tasks * 2):
                trial = list(best_candidate)
                idx = random.randint(0, total_tasks - 1)
                trial[idx] = random.randint(0, max_vms - 1)
                vms = decode_and_build_vms(trial, dags, system_vcpus)
                ok, ms = check_feasible(vms, dags)
                if ok:
                    found_feasible = True
                    if allow_early_exit:
                        return True
                    if ms < gbest_fit:
                        gbest_fit = ms
                        gbest_pos = list(trial)

    return found_feasible
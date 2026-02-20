"""
Master script: replicate ALL paper figures (Fig 4a, 4b, 4c, 5, 6, 7).
"""
import time
import random
import matplotlib.pyplot as plt
from dag_generator import generate_dag_set, DAG
from responseTimeModelFuc import set_dag_structure
from main_runner import run_mixed_criticality_algorithm
from m1_scheduler import check_m1_schedulability
from pso_scheduler import run_pso_algorithm


def _run_trial(dags, vcpu, pso_particles=30, pso_iters=60):
    """Run one trial for all 4 methods. Returns (m0_ok, m1_ok, m2_ok, m3_ok, times)."""
    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

    t0 = time.time()
    m0_result = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)
    time_m0 = time.time() - t0

    t0 = time.time()
    m1_ok = check_m1_schedulability(dags, system_vcpus=vcpu)
    time_m1 = time.time() - t0

    t0 = time.time()
    m2_ok = run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=False,
                              num_particles=pso_particles, iterations=pso_iters)
    time_m2 = time.time() - t0

    t0 = time.time()
    m3_ok = run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=True,
                              m0_result=m0_result, num_particles=pso_particles, iterations=pso_iters)
    time_m3 = time.time() - t0

    return (m0_result is not None, m1_ok, m2_ok, m3_ok,
            time_m0, time_m1, time_m2, time_m3)


def run_fig4a(num_trials=12):
    print("\n" + "=" * 60)
    print("  Fig 4(a): Success Rate vs System vCPUs")
    print("=" * 60)
    vcpu_range = list(range(50, 201, 10))
    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for vcpu in vcpu_range:
        counts = [0, 0, 0, 0]
        print(f"  vCPU={vcpu}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 1000 + vcpu)
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
            r = _run_trial(dags, vcpu)
            for i in range(4):
                counts[i] += int(r[i])
        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    plt.figure(figsize=(8, 5))
    plt.plot(vcpu_range, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
    plt.plot(vcpu_range, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
    plt.plot(vcpu_range, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    plt.plot(vcpu_range, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
    plt.xlabel("System's vCPU"); plt.ylabel("Success Rate")
    plt.title("(a) Success rate vs vCPU count")
    plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
    plt.tight_layout(); plt.savefig('fig4a.png', dpi=200); plt.close()
    print("  Saved: fig4a.png")
    return results


def run_fig4b(num_trials=12):
    print("\n" + "=" * 60)
    print("  Fig 4(b): Success Rate vs Release Frequency Scope")
    print("=" * 60)
    scopes = [(0.25, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 10)]
    labels = ['[0.25,0.5]', '[0.5,1]', '[1,2]', '[2,5]', '[5,10]']
    vcpus = 150
    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for fi, fs in enumerate(scopes):
        counts = [0, 0, 0, 0]
        print(f"  {labels[fi]}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 500 + fi * 100)
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1], freq_scope=fs)
            r = _run_trial(dags, vcpus)
            for i in range(4):
                counts[i] += int(r[i])
        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    x = list(range(len(labels)))
    plt.figure(figsize=(8, 5))
    plt.plot(x, results['M0'], 's-', color='purple', lw=2, label='$M_0$')
    plt.plot(x, results['M1'], 'x-', color='green', lw=2, label='$M_1$')
    plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
    plt.plot(x, results['M3'], '+-', color='orange', lw=2, label='$M_3$')
    plt.xticks(x, labels); plt.xlabel("Release Frequency Scope"); plt.ylabel("Success Rate")
    plt.title("(b) Success rate vs release frequency")
    plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
    plt.tight_layout(); plt.savefig('fig4b.png', dpi=200); plt.close()
    print("  Saved: fig4b.png")


def run_fig4c(num_trials=12):
    print("\n" + "=" * 60)
    print("  Fig 4(c): Success Rate vs Criticality Ratio")
    print("=" * 60)
    ratios = {
        '1:2:3:4': [1, 2, 2, 2, 3, 3, 3, 4, 4, 4],
        '2:3:4:1': [2, 2, 3, 3, 3, 4, 4, 4, 4, 1],
        '3:4:2:1': [3, 3, 3, 4, 4, 4, 4, 2, 2, 1],
        '4:3:2:1': [4, 4, 4, 4, 3, 3, 3, 2, 2, 1],
    }
    vcpus = 150
    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for label, crits in ratios.items():
        counts = [0, 0, 0, 0]
        print(f"  {label}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 800 + hash(label) % 1000)
            dags = []
            for i in range(10):
                d = DAG(i + 1, crits[i])
                d.generate_random()
                dags.append(d)
            r = _run_trial(dags, vcpus)
            for i in range(4):
                counts[i] += int(r[i])
        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    x = list(range(len(ratios)))
    plt.figure(figsize=(8, 5))
    plt.plot(x, results['M0'], 's-', color='purple', lw=2, label='$M_0$')
    plt.plot(x, results['M1'], 'x-', color='green', lw=2, label='$M_1$')
    plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
    plt.plot(x, results['M3'], '+-', color='orange', lw=2, label='$M_3$')
    plt.xticks(x, list(ratios.keys()))
    plt.xlabel("Ratio of DAGs with Different Criticality"); plt.ylabel("Success Rate")
    plt.title("(c) Success rate vs criticality ratio")
    plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
    plt.tight_layout(); plt.savefig('fig4c.png', dpi=200); plt.close()
    print("  Saved: fig4c.png")


def run_fig5(num_trials=8):
    print("\n" + "=" * 60)
    print("  Fig 5: Computation Time vs vCPUs")
    print("=" * 60)
    vcpu_range = list(range(50, 201, 10))
    times = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for vcpu in vcpu_range:
        t_acc = [[], [], [], []]
        print(f"  vCPU={vcpu}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 4000 + vcpu)
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
            r = _run_trial(dags, vcpu, pso_particles=20, pso_iters=40)
            for i in range(4):
                t_acc[i].append(r[4 + i])
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            times[m].append(sum(t_acc[i]) / len(t_acc[i]))
        print(f"M0={times['M0'][-1]:.2f}s M1={times['M1'][-1]:.3f}s "
              f"M2={times['M2'][-1]:.1f}s M3={times['M3'][-1]:.1f}s")

    plt.figure(figsize=(8, 5))
    plt.semilogy(vcpu_range, times['M0'], 's-', color='purple', lw=2, label='$M_0$')
    plt.semilogy(vcpu_range, times['M1'], 'x-', color='green', lw=2, label='$M_1$')
    plt.semilogy(vcpu_range, times['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
    plt.semilogy(vcpu_range, times['M3'], '+-', color='orange', lw=2, label='$M_3$')
    plt.xlabel("System's vCPU"); plt.ylabel("Computation Time [s]")
    plt.title("Fig 5: Computation time vs vCPU count")
    plt.grid(True, ls='--', alpha=0.5, which='both'); plt.legend()
    plt.tight_layout(); plt.savefig('fig5.png', dpi=200); plt.close()
    print("  Saved: fig5.png")


def run_fig6(num_trials=12):
    print("\n" + "=" * 60)
    print("  Fig 6: Success Rate vs Server Count")
    print("=" * 60)
    servers = list(range(1, 16))
    total_vcpus = 200
    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for ns in servers:
        per_server = total_vcpus // ns
        counts = [0, 0, 0, 0]
        print(f"  Servers={ns} ({per_server} each)", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 7000 + ns * 100)
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
            for dag in dags:
                set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

            m0_r = run_mixed_criticality_algorithm(dags, system_vcpus=total_vcpus)
            counts[0] += int(m0_r is not None)
            counts[1] += int(check_m1_schedulability(dags, system_vcpus=per_server))
            counts[2] += int(run_pso_algorithm(dags, system_vcpus=total_vcpus, use_m0_init=False,
                                               num_particles=20, iterations=40))
            counts[3] += int(run_pso_algorithm(dags, system_vcpus=total_vcpus, use_m0_init=True,
                                               m0_result=m0_r, num_particles=20, iterations=40))
        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    plt.figure(figsize=(8, 5))
    plt.plot(servers, results['M0'], 's-', color='purple', lw=2, label='$M_0$')
    plt.plot(servers, results['M1'], 'x-', color='green', lw=2, label='$M_1$')
    plt.plot(servers, results['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
    plt.plot(servers, results['M3'], '+-', color='orange', lw=2, label='$M_3$')
    plt.xlabel("Server Count"); plt.ylabel("Success Rate")
    plt.title("Fig 6: Success rate vs server count")
    plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05)
    plt.xticks(servers); plt.legend()
    plt.tight_layout(); plt.savefig('fig6.png', dpi=200); plt.close()
    print("  Saved: fig6.png")


def run_fig7():
    print("\n" + "=" * 60)
    print("  Fig 7: Online Abandonment vs Profiled Period")
    print("=" * 60)
    import math
    from copy import deepcopy
    from online_simulation import get_traffic_factor, check_system_schedulability

    periods = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]
    vcpus = 200

    random.seed(42)
    dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
    for dag in dags:
        set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

    static = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
    if static is None:
        print("  Static schedule failed!"); return

    dags_map = {d.dag_id: d for d in dags}
    base_periods = {}
    for vm in static:
        for task in vm:
            base_periods[(task[0], task[4])] = task[1]

    y = []
    for T in periods:
        hourly = []
        for hour in range(24):
            q = math.floor(hour / T)
            s, e = q * T, (q + 1) * T
            cands = [get_traffic_factor(h) for h in range(24) if h > s and h <= e]
            if not cands: cands = [get_traffic_factor(hour)]
            mult = max(cands)

            cvms = deepcopy(static)
            for vm in cvms:
                for task in vm:
                    bp = base_periods.get((task[0], task[4]), task[1])
                    task[1] = bp / mult

            ab = 0
            while True:
                ok, fid = check_system_schedulability(cvms, dags_map)
                if ok: break
                present = set()
                for vm in cvms:
                    for t in vm: present.add(t[0])
                if not present: break
                cand = min(present, key=lambda d: dags_map[d].criticality)
                mc = dags_map[cand].criticality
                if fid in present and dags_map[fid].criticality == mc: cand = fid
                ab += 1
                cvms = [[t for t in vm if t[0] != cand] for vm in cvms]
                cvms = [vm for vm in cvms if vm]
            hourly.append(ab)
        avg = sum(hourly) / len(hourly)
        y.append(avg)
        print(f"  T={T:>5}h -> abandoned={avg:.2f}")

    plt.figure(figsize=(8, 5))
    plt.plot(periods, y, 's-', color='purple', lw=2, ms=8, label='$M_0$')
    plt.xlabel("Profiled Period T (hours)"); plt.ylabel("Avg. Abandoned Apps")
    plt.title("Fig 7: Profiled period vs abandonment")
    plt.grid(True, ls='--', alpha=0.5); plt.legend()
    plt.tight_layout(); plt.savefig('fig7.png', dpi=200); plt.close()
    print("  Saved: fig7.png")


if __name__ == "__main__":
    print("=" * 60)
    print("  REPLICATING ALL PAPER FIGURES")
    print("=" * 60)
    # run_fig4a(num_trials=12)
    run_fig4b(num_trials=12)
    run_fig4c(num_trials=12)
    run_fig5(num_trials=6)
    run_fig6(num_trials=12)
    run_fig7()
    print("\n" + "=" * 60)
    print("  ALL DONE! Files: fig4a.png fig4b.png fig4c.png fig5.png fig6.png fig7.png")
    print("=" * 60)



#It takes hours to run
# """
# Master script: replicate ALL paper figures with CORRECT parameters.
# Paper: Biao Song et al., Section VII.

# Key parameters from paper:
# - m=5 servers, C_Sp=100 vCPUs each (but single server for Fig 4)
# - 10 DAG applications, tasks [5,20], compute [0.1,0.4]s, comm [0.01,0.1]s
# - PSO: w=0.6, c1=c2=2, iterations=10000, particles=200
# - Fig 4(a): single server, vCPUs 50-200, freq [0.25,10]
# - Fig 4(b): single server, 150 vCPUs, freq varies
# - Fig 4(c): single server, 150 vCPUs, ratios vary
# - Fig 6: 150 total vCPUs, ceil(150/m) per server, m=1..15
# - Fig 7: 3 servers x 50 vCPUs, 10 DAGs
# """
# import time
# import random
# import matplotlib.pyplot as plt
# from dag_generator import generate_dag_set, DAG
# from responseTimeModelFuc import set_dag_structure
# from main_runner import run_mixed_criticality_algorithm
# from m1_scheduler import check_m1_schedulability
# from pso_scheduler import run_pso_algorithm
# import math


# def _setup_dags(dags):
#     for dag in dags:
#         set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)


# def run_fig4a(num_trials=12):
#     """Fig 4(a): Single server, vCPUs 50-200, freq [0.25,10]"""
#     print("\n" + "=" * 60)
#     print("  Fig 4(a): Success Rate vs System vCPUs")
#     print("  Paper: single server, freq [0.25,10], 10 DAGs")
#     print("=" * 60)

#     vcpu_range = list(range(50, 201, 10))
#     results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

#     for vcpu in vcpu_range:
#         counts = [0, 0, 0, 0]
#         print(f"  vCPU={vcpu}", end=" ", flush=True)
#         for trial in range(num_trials):
#             random.seed(trial * 1000 + vcpu)
#             dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1],
#                                     freq_scope=(0.25, 10))
#             _setup_dags(dags)

#             m0 = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)
#             counts[0] += int(m0 is not None)
#             counts[1] += int(check_m1_schedulability(dags, system_vcpus=vcpu))

#             random.seed(trial * 2000 + vcpu)
#             counts[2] += int(run_pso_algorithm(dags, system_vcpus=vcpu,
#                              use_m0_init=False, num_particles=200, iterations=500))
#             random.seed(trial * 3000 + vcpu)
#             counts[3] += int(run_pso_algorithm(dags, system_vcpus=vcpu,
#                              use_m0_init=True, m0_result=m0,
#                              num_particles=200, iterations=500))

#         rates = [c / num_trials for c in counts]
#         for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
#             results[m].append(rates[i])
#         print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

#     plt.figure(figsize=(8, 5))
#     plt.plot(vcpu_range, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
#     plt.plot(vcpu_range, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
#     plt.plot(vcpu_range, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
#     plt.plot(vcpu_range, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
#     plt.xlabel("System's vCPU"); plt.ylabel("Success Rate")
#     plt.title("(a) Success rate vs vCPU count")
#     plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
#     plt.tight_layout(); plt.savefig('fig4a.png', dpi=200); plt.close()
#     print("  Saved: fig4a.png")
#     return results


# def run_fig4b(num_trials=12):
#     """Fig 4(b): Single server, 150 vCPUs, freq varies"""
#     print("\n" + "=" * 60)
#     print("  Fig 4(b): Success Rate vs Release Frequency")
#     print("  Paper: single server, 150 vCPUs")
#     print("=" * 60)

#     scopes = [(0.25, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 10)]
#     labels = ['[0.25,0.5]', '[0.5,1]', '[1,2]', '[2,5]', '[5,10]']
#     vcpus = 150

#     results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

#     for fi, fs in enumerate(scopes):
#         counts = [0, 0, 0, 0]
#         print(f"  {labels[fi]}", end=" ", flush=True)
#         for trial in range(num_trials):
#             random.seed(trial * 500 + fi * 100)
#             dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1],
#                                     freq_scope=fs)
#             _setup_dags(dags)

#             m0 = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
#             counts[0] += int(m0 is not None)
#             counts[1] += int(check_m1_schedulability(dags, system_vcpus=vcpus))

#             random.seed(trial * 600 + fi * 100)
#             counts[2] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
#                              use_m0_init=False, num_particles=200, iterations=500))
#             random.seed(trial * 700 + fi * 100)
#             counts[3] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
#                              use_m0_init=True, m0_result=m0,
#                              num_particles=200, iterations=500))

#         rates = [c / num_trials for c in counts]
#         for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
#             results[m].append(rates[i])
#         print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

#     x = list(range(len(labels)))
#     plt.figure(figsize=(8, 5))
#     plt.plot(x, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
#     plt.plot(x, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
#     plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
#     plt.plot(x, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
#     plt.xticks(x, labels)
#     plt.xlabel("Release Frequency Scope"); plt.ylabel("Success Rate")
#     plt.title("(b) Success rate vs release frequency")
#     plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
#     plt.tight_layout(); plt.savefig('fig4b.png', dpi=200); plt.close()
#     print("  Saved: fig4b.png")


# def run_fig4c(num_trials=12):
#     """Fig 4(c): Single server, 150 vCPUs, ratios vary"""
#     print("\n" + "=" * 60)
#     print("  Fig 4(c): Success Rate vs Criticality Ratio")
#     print("  Paper: 150 vCPUs, freq [0.25,10]")
#     print("=" * 60)

#     ratios = {
#         '1:2:3:4': [1, 2, 2, 2, 3, 3, 3, 4, 4, 4],
#         '2:3:4:1': [2, 2, 3, 3, 3, 4, 4, 4, 4, 1],
#         '3:4:2:1': [3, 3, 3, 4, 4, 4, 4, 2, 2, 1],
#         '4:3:2:1': [4, 4, 4, 4, 3, 3, 3, 2, 2, 1],
#     }
#     vcpus = 150

#     results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

#     for label, crits in ratios.items():
#         counts = [0, 0, 0, 0]
#         print(f"  {label}", end=" ", flush=True)
#         for trial in range(num_trials):
#             random.seed(trial * 800 + hash(label) % 1000)
#             dags = []
#             for i in range(10):
#                 d = DAG(i + 1, crits[i])
#                 d.generate_random(freq_scope=(0.25, 10))
#                 dags.append(d)
#             _setup_dags(dags)

#             m0 = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
#             counts[0] += int(m0 is not None)
#             counts[1] += int(check_m1_schedulability(dags, system_vcpus=vcpus))

#             random.seed(trial * 900 + hash(label) % 1000)
#             counts[2] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
#                              use_m0_init=False, num_particles=200, iterations=500))
#             random.seed(trial * 1100 + hash(label) % 1000)
#             counts[3] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
#                              use_m0_init=True, m0_result=m0,
#                              num_particles=200, iterations=500))

#         rates = [c / num_trials for c in counts]
#         for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
#             results[m].append(rates[i])
#         print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

#     x = list(range(len(ratios)))
#     plt.figure(figsize=(8, 5))
#     plt.plot(x, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
#     plt.plot(x, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
#     plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
#     plt.plot(x, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
#     plt.xticks(x, list(ratios.keys()))
#     plt.xlabel("Ratio of DAGs with Different Criticality"); plt.ylabel("Success Rate")
#     plt.title("(c) Success rate vs criticality ratio")
#     plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
#     plt.tight_layout(); plt.savefig('fig4c.png', dpi=200); plt.close()
#     print("  Saved: fig4c.png")


# def run_fig5(num_trials=6):
#     """Fig 5: Computation time vs vCPUs"""
#     print("\n" + "=" * 60)
#     print("  Fig 5: Computation Time vs vCPUs")
#     print("=" * 60)

#     vcpu_range = list(range(50, 201, 10))
#     times = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

#     for vcpu in vcpu_range:
#         t_acc = [[], [], [], []]
#         print(f"  vCPU={vcpu}", end=" ", flush=True)
#         for trial in range(num_trials):
#             random.seed(trial * 4000 + vcpu)
#             dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1],
#                                     freq_scope=(0.25, 10))
#             _setup_dags(dags)

#             t0 = time.time()
#             m0 = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)
#             t_acc[0].append(time.time() - t0)

#             t0 = time.time()
#             check_m1_schedulability(dags, system_vcpus=vcpu)
#             t_acc[1].append(time.time() - t0)

#             random.seed(trial * 5000 + vcpu)
#             t0 = time.time()
#             run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=False,
#                               num_particles=200, iterations=500)
#             t_acc[2].append(time.time() - t0)

#             random.seed(trial * 6000 + vcpu)
#             t0 = time.time()
#             run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=True,
#                               m0_result=m0, num_particles=200, iterations=500)
#             t_acc[3].append(time.time() - t0)

#         for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
#             times[m].append(sum(t_acc[i]) / len(t_acc[i]))
#         print(f"M0={times['M0'][-1]:.2f}s M1={times['M1'][-1]:.3f}s "
#               f"M2={times['M2'][-1]:.1f}s M3={times['M3'][-1]:.1f}s")

#     plt.figure(figsize=(8, 5))
#     plt.semilogy(vcpu_range, times['M0'], 's-', color='purple', lw=2, label='$M_0$')
#     plt.semilogy(vcpu_range, times['M1'], 'x-', color='green', lw=2, label='$M_1$')
#     plt.semilogy(vcpu_range, times['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
#     plt.semilogy(vcpu_range, times['M3'], '+-', color='orange', lw=2, label='$M_3$')
#     plt.xlabel("System's vCPU"); plt.ylabel("Computation Time [s]")
#     plt.title("Fig 5: Computation time vs vCPU count")
#     plt.grid(True, ls='--', alpha=0.5, which='both'); plt.legend()
#     plt.tight_layout(); plt.savefig('fig5.png', dpi=200); plt.close()
#     print("  Saved: fig5.png")


# def run_fig6(num_trials=12):
#     """Fig 6: 150 total vCPUs split across 1-15 servers.
#     Paper: ALL methods get ceil(150/m) per server."""
#     print("\n" + "=" * 60)
#     print("  Fig 6: Success Rate vs Server Count")
#     print("  Paper: 150 total, ceil(150/m) per server for ALL methods")
#     print("=" * 60)

#     servers = list(range(1, 16))
#     total_vcpus = 150
#     results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

#     for ns in servers:
#         per_server = math.ceil(total_vcpus / ns)
#         counts = [0, 0, 0, 0]
#         print(f"  Servers={ns} ({per_server} vCPUs each)", end=" ", flush=True)
#         for trial in range(num_trials):
#             random.seed(trial * 7000 + ns * 100)
#             dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1],
#                                     freq_scope=(0.25, 10))
#             _setup_dags(dags)

#             # ALL methods use per_server vCPUs (single server view)
#             m0 = run_mixed_criticality_algorithm(dags, system_vcpus=per_server)
#             counts[0] += int(m0 is not None)
#             counts[1] += int(check_m1_schedulability(dags, system_vcpus=per_server))

#             random.seed(trial * 8000 + ns * 100)
#             counts[2] += int(run_pso_algorithm(dags, system_vcpus=per_server,
#                              use_m0_init=False, num_particles=100, iterations=300))
#             random.seed(trial * 9000 + ns * 100)
#             counts[3] += int(run_pso_algorithm(dags, system_vcpus=per_server,
#                              use_m0_init=True, m0_result=m0,
#                              num_particles=100, iterations=300))

#         rates = [c / num_trials for c in counts]
#         for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
#             results[m].append(rates[i])
#         print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

#     plt.figure(figsize=(8, 5))
#     plt.plot(servers, results['M0'], 's-', color='purple', lw=2, label='$M_0$')
#     plt.plot(servers, results['M1'], 'x-', color='green', lw=2, label='$M_1$')
#     plt.plot(servers, results['M2'], 'o-', color='dodgerblue', lw=2, label='$M_2$')
#     plt.plot(servers, results['M3'], '+-', color='orange', lw=2, label='$M_3$')
#     plt.xlabel("Server Count"); plt.ylabel("Success Rate")
#     plt.title("Fig 6: Success rate vs server count")
#     plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05)
#     plt.xticks(servers); plt.legend()
#     plt.tight_layout(); plt.savefig('fig6.png', dpi=200); plt.close()
#     print("  Saved: fig6.png")


# def run_fig7():
#     """Fig 7: 3 servers x 50 vCPUs, 10 DAGs, profiled periods vary"""
#     print("\n" + "=" * 60)
#     print("  Fig 7: Online Abandonment vs Profiled Period")
#     print("  Paper: 3 servers x 50 vCPUs, 10 DAGs")
#     print("=" * 60)

#     from copy import deepcopy
#     from online_simulation import get_traffic_factor, check_system_schedulability

#     periods = [0.5, 1, 2, 3, 4, 6, 8, 12, 24]
#     vcpus = 50  # Per server (paper: 3 servers x 50)

#     random.seed(42)
#     dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1],
#                             freq_scope=(0.25, 10))
#     _setup_dags(dags)

#     static = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
#     if static is None:
#         print("  Static failed, trying 75 vCPUs...")
#         static = run_mixed_criticality_algorithm(dags, system_vcpus=75)
#     if static is None:
#         print("  Static failed!"); return

#     dags_map = {d.dag_id: d for d in dags}
#     base_periods = {}
#     for vm in static:
#         for task in vm:
#             base_periods[(task[0], task[4])] = task[1]

#     y = []
#     for T in periods:
#         hourly = []
#         for hour in range(24):
#             q = math.floor(hour / T)
#             s, e = q * T, (q + 1) * T
#             cands = [get_traffic_factor(h) for h in range(24) if h > s and h <= e]
#             if not cands:
#                 cands = [get_traffic_factor(hour)]
#             mult = max(cands)

#             cvms = deepcopy(static)
#             for vm in cvms:
#                 for task in vm:
#                     bp = base_periods.get((task[0], task[4]), task[1])
#                     task[1] = bp / mult

#             ab = 0
#             while True:
#                 ok, fid = check_system_schedulability(cvms, dags_map)
#                 if ok:
#                     break
#                 present = set()
#                 for vm in cvms:
#                     for t in vm:
#                         present.add(t[0])
#                 if not present:
#                     break
#                 cand = min(present, key=lambda d: dags_map[d].criticality)
#                 mc = dags_map[cand].criticality
#                 if fid in present and dags_map[fid].criticality == mc:
#                     cand = fid
#                 ab += 1
#                 cvms = [[t for t in vm if t[0] != cand] for vm in cvms]
#                 cvms = [vm for vm in cvms if vm]
#             hourly.append(ab)

#         avg = sum(hourly) / len(hourly)
#         y.append(avg)
#         print(f"  T={T:>5}h -> abandoned={avg:.2f}")

#     plt.figure(figsize=(8, 5))
#     plt.plot(periods, y, 's-', color='purple', lw=2, ms=8, label='$M_0$')
#     plt.xlabel("Profiled Period T (hours)")
#     plt.ylabel("Avg. Abandoned Apps per Hour")
#     plt.title("Fig 7: Profiled period vs abandonment")
#     plt.grid(True, ls='--', alpha=0.5)
#     plt.legend()
#     plt.tight_layout()
#     plt.savefig('fig7.png', dpi=200)
#     print("  Saved: fig7.png")
#     plt.close()


# if __name__ == "__main__":
#     print("=" * 60)
#     print("  REPLICATING ALL PAPER FIGURES")
#     print("  WITH CORRECT PAPER PARAMETERS")
#     print("=" * 60)
#     run_fig4a(num_trials=12)
#     run_fig4b(num_trials=12)
#     run_fig4c(num_trials=12)
#     run_fig5(num_trials=6)
#     run_fig6(num_trials=12)
#     run_fig7()
#     print("\n" + "=" * 60)
#     print("  ALL DONE!")
#     print("=" * 60)
"""Fig 4(b) fixed: use 100 vCPUs (paper's default for b/c)"""
import random
import matplotlib.pyplot as plt
from dag_generator import generate_dag_set
from responseTimeModelFuc import set_dag_structure
from main_runner import run_mixed_criticality_algorithm
from m1_scheduler import check_m1_schedulability
from pso_scheduler import run_pso_algorithm


def run_fig4b(num_trials=12):
    print("=" * 60)
    print("  Fig 4(b) FIXED: 100 vCPUs")
    print("=" * 60)

    scopes = [(0.25, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 10)]
    labels = ['[0.25,0.5]', '[0.5,1]', '[1,2]', '[2,5]', '[5,10]']
    vcpus = 100  # Paper uses ~100 for Fig 4b/4c

    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for fi, fs in enumerate(scopes):
        counts = [0, 0, 0, 0]
        print(f"  {labels[fi]}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 500 + fi * 100)
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1], freq_scope=fs)
            for dag in dags:
                set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

            m0_result = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
            if m0_result is not None:
                counts[0] += 1
            if check_m1_schedulability(dags, system_vcpus=vcpus):
                counts[1] += 1

            random.seed(trial * 600 + fi * 100)
            if run_pso_algorithm(dags, system_vcpus=vcpus, use_m0_init=False,
                                 num_particles=30, iterations=60):
                counts[2] += 1
            random.seed(trial * 700 + fi * 100)
            if run_pso_algorithm(dags, system_vcpus=vcpus, use_m0_init=True,
                                 m0_result=m0_result, num_particles=30, iterations=60):
                counts[3] += 1

        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    x = list(range(len(labels)))
    plt.figure(figsize=(8, 5))
    plt.plot(x, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
    plt.plot(x, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
    plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    plt.plot(x, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
    plt.xticks(x, labels)
    plt.xlabel("Release Frequency Scope")
    plt.ylabel("Success Rate")
    plt.title("(b) Success rate vs release frequency")
    plt.grid(True, ls='--', alpha=0.5)
    plt.ylim(-0.05, 1.05)
    plt.legend()
    plt.tight_layout()
    plt.savefig('fig4b.png', dpi=200)
    print("  Saved: fig4b.png")
    plt.close()


if __name__ == "__main__":
    run_fig4b()
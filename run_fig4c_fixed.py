"""Fig 4(c) fixed: use higher frequency to create pressure"""
import random
import matplotlib.pyplot as plt
from dag_generator import DAG
from responseTimeModelFuc import set_dag_structure
from main_runner import run_mixed_criticality_algorithm
from m1_scheduler import check_m1_schedulability
from pso_scheduler import run_pso_algorithm


def run_fig4c(num_trials=12):
    print("=" * 60)
    print("  Fig 4(c) FIXED: tighter frequency for pressure")
    print("=" * 60)

    ratios = {
        '1:2:3:4': [1, 2, 2, 2, 3, 3, 3, 4, 4, 4],
        '2:3:4:1': [2, 2, 3, 3, 3, 4, 4, 4, 4, 1],
        '3:4:2:1': [3, 3, 3, 4, 4, 4, 4, 2, 2, 1],
        '4:3:2:1': [4, 4, 4, 4, 3, 3, 3, 2, 2, 1],
    }
    vcpus = 100  # Tighter than 150 to create pressure

    results = {m: [] for m in ['M0', 'M1', 'M2', 'M3']}

    for label, crits in ratios.items():
        counts = [0, 0, 0, 0]
        print(f"  {label}", end=" ", flush=True)
        for trial in range(num_trials):
            random.seed(trial * 800 + hash(label) % 1000)
            dags = []
            for i in range(10):
                d = DAG(i + 1, crits[i])
                d.generate_random(freq_scope=(2, 10))  # Higher freq = harder
                dags.append(d)
            for d in dags:
                set_dag_structure(d.dag_id, d.num_tasks, d.edges, d.edge_weights)

            m0 = run_mixed_criticality_algorithm(dags, system_vcpus=vcpus)
            counts[0] += int(m0 is not None)
            counts[1] += int(check_m1_schedulability(dags, system_vcpus=vcpus))

            random.seed(trial * 900 + hash(label) % 1000)
            counts[2] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
                             use_m0_init=False, num_particles=80, iterations=150))
            random.seed(trial * 1100 + hash(label) % 1000)
            counts[3] += int(run_pso_algorithm(dags, system_vcpus=vcpus,
                             use_m0_init=True, m0_result=m0,
                             num_particles=80, iterations=150))

        rates = [c / num_trials for c in counts]
        for i, m in enumerate(['M0', 'M1', 'M2', 'M3']):
            results[m].append(rates[i])
        print(f"M0={rates[0]:.2f} M1={rates[1]:.2f} M2={rates[2]:.2f} M3={rates[3]:.2f}")

    x = list(range(len(ratios)))
    plt.figure(figsize=(8, 5))
    plt.plot(x, results['M0'], 's-', color='purple', lw=2, ms=7, label='$M_0$')
    plt.plot(x, results['M1'], 'x-', color='green', lw=2, ms=8, label='$M_1$')
    plt.plot(x, results['M2'], 'o-', color='dodgerblue', lw=2, ms=7, label='$M_2$')
    plt.plot(x, results['M3'], '+-', color='orange', lw=2, ms=8, label='$M_3$')
    plt.xticks(x, list(ratios.keys()))
    plt.xlabel("Ratio of DAGs with Different Criticality")
    plt.ylabel("Success Rate")
    plt.title("(c) Success rate vs criticality ratio")
    plt.grid(True, ls='--', alpha=0.5); plt.ylim(-0.05, 1.05); plt.legend()
    plt.tight_layout(); plt.savefig('fig4c.png', dpi=200); plt.close()
    print("  Saved: fig4c.png")


if __name__ == "__main__":
    run_fig4c()
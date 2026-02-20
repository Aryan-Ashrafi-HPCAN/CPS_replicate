import matplotlib.pyplot as plt
import random
from dag_generator import generate_dag_set
from responseTimeModelFuc import set_dag_structure
from pso_scheduler import run_pso_algorithm
from main_runner import run_mixed_criticality_algorithm


def run_pso_experiment():
    print("=============================================")
    print("  Running M2 (PSO) and M3 (PSO+M0)")
    print("  Using SAME schedulability check as M0")
    print("=============================================")

    vcpu_range = range(50, 201, 10)
    num_trials = 8
    m2_rates = []
    m3_rates = []

    for vcpu in vcpu_range:
        m2_s, m3_s = 0, 0
        print(f"vCPU={vcpu} ...", end=" ", flush=True)

        for trial in range(num_trials):
            random.seed(trial * 100 + vcpu)  # Reproducible per trial
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])

            for dag in dags:
                set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

            # M0 first (needed for M3 seeding)
            m0_result = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)

            # M2: PSO random (30 particles, 60 iterations)
            random.seed(trial * 200 + vcpu)
            if run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=False,
                                 num_particles=30, iterations=60):
                m2_s += 1

            # M3: PSO seeded with M0 (30 particles, 60 iterations)
            random.seed(trial * 300 + vcpu)
            if run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=True,
                                 m0_result=m0_result, num_particles=30, iterations=60):
                m3_s += 1

        m2_rates.append(m2_s / num_trials)
        m3_rates.append(m3_s / num_trials)
        print(f"M2={m2_rates[-1]:.2f}  M3={m3_rates[-1]:.2f}")

    print(f"\nM2_RATES = {m2_rates}")
    print(f"M3_RATES = {m3_rates}")

    plt.figure(figsize=(10, 6))
    plt.plot(list(vcpu_range), m2_rates, marker='o', linestyle='-', color='skyblue',
             linewidth=2, label='M2 (PSO)')
    plt.plot(list(vcpu_range), m3_rates, marker='^', linestyle='-', color='orange',
             linewidth=2, label='M3 (PSO+M0)')
    plt.xlabel('System vCPUs')
    plt.ylabel('Success Rate')
    plt.title('M2 & M3 Replication')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.ylim(-0.05, 1.05)
    plt.legend()
    plt.tight_layout()
    plt.savefig('result_m2_m3.png', dpi=200)
    print("Saved: result_m2_m3.png")


if __name__ == "__main__":
    run_pso_experiment()
import matplotlib.pyplot as plt
import random
from dag_generator import generate_dag_set
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc
from main_runner import run_mixed_criticality_algorithm
from m1_scheduler import check_m1_schedulability
from pso_scheduler import run_pso_algorithm


def run_full_comparison():
    print("Running Final Comparison Experiment (M0 vs M1 vs M2 vs M3)...")

    vcpu_range = range(50, 201, 10)
    num_trials = 10

    m0_rates = []
    m1_rates = []
    m2_rates = []
    m3_rates = []

    for vcpu in vcpu_range:
        m0_s, m1_s, m2_s, m3_s = 0, 0, 0, 0
        print(f"Testing vCPU={vcpu} ...", end=" ", flush=True)

        for _ in range(num_trials):
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])

            # Register structures
            for dag in dags:
                set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

            # M0: Proposed DP
            m0_result = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)
            if m0_result is not None:
                m0_s += 1

            # M1: Single VM
            if check_m1_schedulability(dags, system_vcpus=vcpu):
                m1_s += 1

            # M2: PSO random init
            if run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=False,
                                 num_particles=30, iterations=50):
                m2_s += 1

            # M3: PSO seeded with M0
            if run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=True,
                                 m0_result=m0_result, num_particles=30, iterations=50):
                m3_s += 1

        m0_rates.append(m0_s / num_trials)
        m1_rates.append(m1_s / num_trials)
        m2_rates.append(m2_s / num_trials)
        m3_rates.append(m3_s / num_trials)
        print(f"M0={m0_rates[-1]:.2f} M1={m1_rates[-1]:.2f} "
              f"M2={m2_rates[-1]:.2f} M3={m3_rates[-1]:.2f}")

    # Plotting
    plt.figure(figsize=(10, 6))
    plt.plot(list(vcpu_range), m0_rates, marker='s', linestyle='-', color='purple', label='M0 (Proposed)')
    plt.plot(list(vcpu_range), m1_rates, marker='x', linestyle='-', color='green', label='M1 (Single VM)')
    plt.plot(list(vcpu_range), m2_rates, marker='o', linestyle='-', color='skyblue', label='M2 (PSO)')
    plt.plot(list(vcpu_range), m3_rates, marker='+', linestyle='-', color='orange', label='M3 (PSO+Init)')

    plt.title('Replication of Fig. 4a: Comparison of Success Rates')
    plt.xlabel("System's vCPU")
    plt.ylabel('Success Rate')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.ylim(-0.05, 1.05)
    plt.legend()
    plt.savefig('final_replication_fig_4a.png')
    print("\nFinal Plot saved as 'final_replication_fig_4a.png'")
    plt.show()


if __name__ == "__main__":
    run_full_comparison()
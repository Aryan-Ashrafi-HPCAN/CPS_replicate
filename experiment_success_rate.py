import matplotlib.pyplot as plt
import random
from dag_generator import generate_dag_set
from responseTimeModelFuc import set_dag_structure
from main_runner import run_mixed_criticality_algorithm


def run_scalability_experiment():
    print("Running Replication Experiment for Fig. 4a (Success Rate vs vCPUs)...")

    vcpu_range = range(50, 201, 10)
    num_trials = 20
    success_rates = []

    for vcpu in vcpu_range:
        success_count = 0
        print(f"Testing vCPUs: {vcpu} ...", end=" ")

        for _ in range(num_trials):
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])

            # Register structure with edge_weights
            for dag in dags:
                set_dag_structure(dag.dag_id, dag.num_tasks, dag.edges, dag.edge_weights)

            schedule = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)

            if schedule is not None:
                success_count += 1

        rate = success_count / num_trials
        success_rates.append(rate)
        print(f"Success Rate: {rate:.2f}")

    plt.figure(figsize=(10, 6))
    plt.plot(list(vcpu_range), success_rates, marker='o', linestyle='-', color='blue', label='M0 (Replicated)')
    plt.title('Replication of Fig. 4a: Success Rate vs System vCPUs')
    plt.xlabel('System vCPUs')
    plt.ylabel('Success Rate')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.ylim(-0.05, 1.05)
    plt.legend()
    plt.savefig('replication_fig_4a.png')
    print("\nResult saved as 'replication_fig_4a.png'")
    plt.show()


if __name__ == "__main__":
    run_scalability_experiment()
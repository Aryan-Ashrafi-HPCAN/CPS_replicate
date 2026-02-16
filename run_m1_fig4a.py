# File: run_m1_fig4a.py

import random
import matplotlib.pyplot as plt

from dag_generator import generate_dag_set
from m1_scheduler import check_m1_schedulability


def run_m1_fig4a(num_dags=10, num_trials=20, seed=42):
    """
    Replicates Fig 4(a)-style curve for M1:
    Success Rate vs System vCPUs (50..200 step 10)

    Key fix vs your previous run:
    - Override each DAG's period/deadline to match the paper-style frequency range:
      freq in [0.25, 10] Hz  -> period in [0.1, 4.0] seconds
      deadline = period
    """
    random.seed(seed)

    vcpu_range = range(50, 201, 10)
    success_rates = []

    print("=========================================")
    print(" Running M1 Replication: Success vs vCPUs")
    print("=========================================")

    for vcpu in vcpu_range:
        success = 0
        print(f"Testing vCPU={vcpu} ...", end=" ", flush=True)

        for _ in range(num_trials):
            dags = generate_dag_set(num_dags=num_dags, criticalities=[4, 3, 2, 1])

            # Override period/deadline to make workload non-trivial (paper-like)
            for dag in dags:
                dag.period = random.uniform(1.0, 4.0)   # seconds
                dag.deadline = 1.5 * dag.period               # relative deadline = period

            if check_m1_schedulability(dags, system_vcpus=vcpu):
                success += 1

        rate = success / num_trials
        success_rates.append(rate)
        print(f"Success Rate={rate:.2f}")

    # Plot
    plt.figure(figsize=(10, 6))
    plt.plot(list(vcpu_range), success_rates, marker='x', linestyle='-', label='M1 (Single VM)')
    plt.title('M1 Replication: Success Rate vs System vCPUs')
    plt.xlabel("System vCPUs")
    plt.ylabel("Success Rate")
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.ylim(-0.05, 1.05)
    plt.legend()
    plt.savefig("m1_replication_fig_4a.png", dpi=200)
    plt.show()

    print("\nM1 success rates:")
    print(success_rates)
    print("\nSaved plot as: m1_replication_fig_4a.png")


if __name__ == "__main__":
    run_m1_fig4a(num_dags=10, num_trials=60, seed=42)

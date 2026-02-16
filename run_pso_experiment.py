import matplotlib.pyplot as plt
import random
from dag_generator import generate_dag_set
from responseTimeModelFuc import set_dag_structure
# Import the PSO function from your file
from pso_scheduler import run_pso_algorithm

def run_pso_experiment():
    print("=========================================")
    print("   Running M2 (Standard PSO) Experiment")
    print("=========================================")
    
    # Settings (Same range as paper)
    vcpu_range = range(50, 201, 10) 
    
    # NOTE: PSO is slower than M0. We use 5 trials to get results reasonably fast.
    # You can increase this to 10 or 20 if you have time.
    num_trials = 5  
    
    success_rates = []

    for vcpu in vcpu_range:
        success_count = 0
        print(f"Testing vCPUs: {vcpu} ...", end=" ", flush=True)
        
        for t in range(num_trials):
            # 1. Generate DAGs
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
            
            # 2. Register structure (Required for response time check)
            for dag in dags:
                binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
                set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)

            # 3. Run PSO (M2)
            # use_m0_init=False ensures it runs as Standard PSO (M2)
            if run_pso_algorithm(dags, system_vcpus=vcpu, use_m0_init=False):
                success_count += 1
                
        rate = success_count / num_trials
        success_rates.append(rate)
        print(f"Success Rate: {rate:.2f}")

    print("\n=== M2 Results Complete ===")
    print("Copy these results to merge later:")
    print(f"M2_RATES = {success_rates}")
    
    # Optional: Save a temporary plot
    plt.figure(figsize=(10, 6))
    plt.plot(list(vcpu_range), success_rates, marker='o', linestyle='-', color='skyblue', label='M2 (PSO)')
    plt.xlabel('System vCPUs')
    plt.ylabel('Success Rate')
    plt.title('M2 (PSO) Success Rate')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    plt.savefig('result_m2_pso.png')
    print("Saved check plot to 'result_m2_pso.png'")

if __name__ == "__main__":
    run_pso_experiment()
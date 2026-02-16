import matplotlib.pyplot as plt
import random
from dag_generator import generate_dag_set
from responseTimeModelFuc import set_dag_structure
from main_runner import run_mixed_criticality_algorithm

def run_scalability_experiment():
    print("Running Replication Experiment for Fig. 4a (Success Rate vs vCPUs)...")
    
    # تنظیمات آزمایش طبق مقاله
    vcpu_range = range(50, 201, 10) # از 50 تا 200 با گام 10
    num_trials = 20 # تعداد دفعات تست برای هر vCPU (برای میانگین‌گیری)
    success_rates = []

    for vcpu in vcpu_range:
        success_count = 0
        print(f"Testing vCPUs: {vcpu} ...", end=" ")
        
        for _ in range(num_trials):
            # 1. تولید گراف‌های جدید برای هر تست
            # طبق مقاله حدود 10 تا 20 گراف در هر ست
            dags = generate_dag_set(num_dags=10, criticalities=[4, 3, 2, 1])
            
            # ثبت ساختار گراف‌ها
            for dag in dags:
                binary_edges = [[1 if dag.edges[i][j] > 0 else 0 for j in range(dag.num_tasks)] for i in range(dag.num_tasks)]
                set_dag_structure(dag.dag_id, dag.num_tasks, binary_edges)

            # 2. اجرای الگوریتم
            schedule = run_mixed_criticality_algorithm(dags, system_vcpus=vcpu)
            
            # 3. بررسی موفقیت (اگر خروجی None نباشد یعنی موفق شده)
            if schedule is not None:
                success_count += 1
        
        # محاسبه نرخ موفقیت (بین 0 تا 1)
        rate = success_count / num_trials
        success_rates.append(rate)
        print(f"Success Rate: {rate:.2f}")

    # رسم نمودار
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
    # رندوم سید را برمی‌داریم تا نتایج واقعی‌تر و تصادفی باشند
    # random.seed(42) 
    run_scalability_experiment()
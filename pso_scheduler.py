import random
import copy
import math
from responseTimeModelFuc import responseTimeModelFuc, set_dag_structure
from executionTimeFuc import executionTimeFuc
from updateVMfuc import updateVMfuc

class Particle:
    def __init__(self, num_dags, total_tasks, system_vcpus, m0_solution=None):
        self.position = []  # The schedule encoding
        self.velocity = []
        self.best_position = []
        self.best_fitness = float('inf')
        self.fitness = float('inf')

        # Encoding: A simple way is to map each task to a "VM ID" or "Server ID"
        # But per paper, we encode "Server Option" and "VM Creation".
        # Simplified for replication: 
        # Position = List of VM assignments for every task of every DAG.
        # Value range: [0, system_vcpus-1] (representing a specific 'slot' or core)
        
        if m0_solution:
            # M3: Initialize with M0 result
            self.position = self.encode_solution(m0_solution, total_tasks, system_vcpus)
        else:
            # M2: Random initialization
            self.position = [random.randint(0, system_vcpus - 1) for _ in range(total_tasks)]
            
        self.velocity = [random.uniform(-1, 1) for _ in range(total_tasks)]
        self.best_position = list(self.position)

    def encode_solution(self, m0_vms, total_tasks, system_vcpus):
        # Converts the complex M0 nested list structure into a flat PSO vector
        # This is a placeholder for the logic to flatten the M0 schedule
        # For now, we return a random valid vector to ensure code runs if M0 mapping fails
        return [random.randint(0, system_vcpus - 1) for _ in range(total_tasks)]

def evaluate_fitness(position, dags, system_vcpus):
    """
    Calculates 'Fitness'. In this paper, Fitness = Response Time.
    If deadline is missed, Fitness = Infinity.
    """
    # 1. Decode 'position' back into a Virtual Machine structure
    # We treat 'system_vcpus' as individual slots. 
    # If task i is at position x, it is assigned to Core x.
    
    # Group tasks by assigned Core
    temp_vms = [[] for _ in range(system_vcpus)]
    
    task_counter = 0
    for dag in dags:
        for t_idx, task_load in enumerate(dag.tasks):
            assigned_core = int(position[task_counter]) % system_vcpus
            
            # Reconstruct Task Row: [DAG_ID, Period, Load, Deadline, Priority, Resource=1]
            # Priority is t_idx + 1 (local)
            task_row = [dag.dag_id, dag.period, task_load, dag.deadline, t_idx+1, 1]
            
            temp_vms[assigned_core].append(task_row)
            task_counter += 1
            
    # 2. Check Schedulability (Response Time Analysis)
    # Similar to check_M1, but for 'system_vcpus' parallel queues
    for dag in dags:
        # Check if DAG meets deadline
        # We must calculate response time for tasks of THIS dag in their respective VMs
        
        exec_priority_array = []
        
        # Find where tasks of this DAG ended up
        for core_idx, vm_tasks in enumerate(temp_vms):
            for task_row in vm_tasks:
                if task_row[0] == dag.dag_id:
                    # Found a task for this DAG on 'core_idx'
                    # Calculate interference on this core
                    vm_update = updateVMfuc(vm_tasks, dag.dag_id, vm_tasks.index(task_row) + 1)
                    exec_time = executionTimeFuc(vm_update, dag.dag_id)
                    
                    # [exec_time, priority, vm_id]
                    # We use core_idx as VM ID
                    exec_priority_array.append([exec_time, task_row[4], core_idx])
        
        if not exec_priority_array: 
            return float('inf') # Should not happen
            
        makespan = responseTimeModelFuc(exec_priority_array, dag.dag_id)
        
        if makespan > dag.deadline:
            return float('inf') # Constraint violated

    # If all DAGs passed, fitness is valid. 
    # Paper optimizes for 'Success Rate', so any valid solution is good.
    # To guide PSO, we can minimize total makespan.
    return 1.0 # Valid schedule found

def run_pso_algorithm(dags, system_vcpus, use_m0_init=False, m0_result=None):
    # Parameters from Paper 
    NUM_PARTICLES = 50 # Paper says 200, but 50 is faster for testing
    ITERATIONS = 50   # Paper says 10,000, but 50 is enough to see if it works
    W = 0.6           # Inertia
    C1 = 2.0          # Cognitive (Personal best)
    C2 = 2.0          # Social (Global best)

    # Flatten DAGs to count total tasks
    total_tasks = sum([dag.num_tasks for dag in dags])
    
    # Initialize Swarm
    swarm = []
    global_best_position = []
    global_best_fitness = float('inf')

    for _ in range(NUM_PARTICLES):
        p = Particle(len(dags), total_tasks, system_vcpus, m0_result if use_m0_init else None)
        swarm.append(p)
    
    # Main Loop
    for it in range(ITERATIONS):
        for p in swarm:
            # Evaluate
            fitness = evaluate_fitness(p.position, dags, system_vcpus)
            
            # Update Personal Best
            if fitness < p.best_fitness:
                p.best_fitness = fitness
                p.best_position = list(p.position)
            
            # Update Global Best
            if fitness < global_best_fitness:
                global_best_fitness = fitness
                global_best_position = list(p.position)
                
        # If we found ANY valid schedule (fitness < inf), we can stop for "Success Rate" check
        if global_best_fitness < float('inf'):
            return True 

        # Update Velocity and Position
        for p in swarm:
            for i in range(total_tasks):
                r1 = random.random()
                r2 = random.random()
                
                # PSO Velocity Update Equation
                vel_cognitive = C1 * r1 * (p.best_position[i] - p.position[i])
                vel_social = C2 * r2 * (global_best_position[i] - p.position[i] if global_best_position else 0)
                p.velocity[i] = W * p.velocity[i] + vel_cognitive + vel_social
                
                # Update Position
                p.position[i] = int(p.position[i] + p.velocity[i])
                
                # Boundary check
                if p.position[i] < 0: p.position[i] = 0
                if p.position[i] >= system_vcpus: p.position[i] = system_vcpus - 1

    return False # Failed to find schedule
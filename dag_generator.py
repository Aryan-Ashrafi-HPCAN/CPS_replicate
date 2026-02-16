# FileName: dag_generator.py
import random

class DAG:
    def __init__(self, dag_id, criticality):
        self.dag_id = dag_id
        self.criticality = criticality
        self.tasks = []
        self.edges = [] 
        self.num_tasks = 0
        self.deadline = 0
        self.period = 0
        self.priorities = []

    def generate_random(self):
        self.num_tasks = random.randint(5, 20)
        self.tasks = [random.uniform(0.1, 0.4) for _ in range(self.num_tasks)]
        self.edges = [[0.0] * self.num_tasks for _ in range(self.num_tasks)]
        
        for i in range(self.num_tasks):
            if i < self.num_tasks - 1:
                target = random.randint(i + 1, self.num_tasks - 1)
                self.edges[i][target] = random.uniform(0.01, 0.1)
                for j in range(i + 1, self.num_tasks):
                    if j != target and random.random() < 0.3:
                        self.edges[i][j] = random.uniform(0.01, 0.1)

        # FIX: Increased deadline factor from 1.5 to 4.0 to survive Mode 4 scaling
        total_exec = sum(self.tasks)
        self.deadline = total_exec * 4.0 
        self.period = self.deadline 

def generate_dag_set(num_dags, criticalities):
    dags = []
    for i in range(num_dags):
        c = criticalities[i % len(criticalities)]
        d = DAG(i + 1, c)
        d.generate_random()
        dags.append(d)
    return dags
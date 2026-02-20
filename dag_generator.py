# FileName: dag_generator.py
import random


class DAG:
    def __init__(self, dag_id, criticality):
        self.dag_id = dag_id
        self.criticality = criticality
        self.tasks = []
        self.edges = []
        self.edge_weights = []
        self.num_tasks = 0
        self.deadline = 0
        self.period = 0
        self.frequencies = []

    def generate_random(self, freq_scope=(0.25, 10)):
        self.num_tasks = random.randint(5, 20)
        self.tasks = [random.uniform(0.1, 0.4) for _ in range(self.num_tasks)]

        self.edges = [[0] * self.num_tasks for _ in range(self.num_tasks)]
        self.edge_weights = [[0.0] * self.num_tasks for _ in range(self.num_tasks)]

        for i in range(self.num_tasks):
            if i < self.num_tasks - 1:
                target = random.randint(i + 1, self.num_tasks - 1)
                self.edges[i][target] = 1
                self.edge_weights[i][target] = random.uniform(0.01, 0.1)
                for j in range(i + 1, self.num_tasks):
                    if j != target and random.random() < 0.3:
                        self.edges[i][j] = 1
                        self.edge_weights[i][j] = random.uniform(0.01, 0.1)

        # Deadline: CPL * 1.8-2.5 — matches paper behavior where
        # M0 starts ~0.3 at 50 vCPUs, reaches 1.0 around 120-150
        cpl = self._critical_path_length()
        self.deadline = cpl * random.uniform(1.8, 2.5)
        self.period = self.deadline

        base_freq = random.uniform(freq_scope[0], freq_scope[1] / self.criticality)
        self.frequencies = []
        for k in range(self.criticality):
            self.frequencies.append(base_freq * (k + 1))

    def _critical_path_length(self):
        memo = [0.0] * self.num_tasks
        for i in range(self.num_tasks - 1, -1, -1):
            max_succ = 0.0
            for j in range(i + 1, self.num_tasks):
                if self.edges[i][j]:
                    val = self.edge_weights[i][j] + memo[j]
                    if val > max_succ:
                        max_succ = val
            memo[i] = self.tasks[i] + max_succ
        return max(memo)


def generate_dag_set(num_dags, criticalities, freq_scope=(0.25, 10)):
    dags = []
    for i in range(num_dags):
        c = criticalities[i % len(criticalities)]
        d = DAG(i + 1, c)
        d.generate_random(freq_scope=freq_scope)
        dags.append(d)
    return dags
import math
import random

EXACT_BINOMIAL_LIMIT = 300

def select(p, s, h):
    q = 1.0 - p
    w_AA = 1.0 + s
    w_Aa = 1.0 + h * s
    w_aa = 1.0
    w_bar = p * p * w_AA + 2 * p * q * w_Aa + q * q * w_aa
    return (p * p * w_AA + p * q * w_Aa) / w_bar

def mutate(p, u):
    return p * (1.0 - u) + (1.0 - p) * u

def migrate(p, m, barrier):
    new_p = list(p)
    for i in range(len(p)):
        if i > 0 and not barrier[i - 1]:
            new_p[i] += (m / 2) * (p[i - 1] - p[i])
        if i < len(p) - 1 and not barrier[i]:
            new_p[i] += (m / 2) * (p[i + 1] - p[i])
    return new_p

def binomial(rng, n, p):
    if p <= 0.0:
        return 0
    if p >= 1.0:
        return n
    if n <= EXACT_BINOMIAL_LIMIT:
        count = 0
        for i in range(n):
            if rng.random() < p:
                count += 1
        return count
    mean = n * p
    sd = math.sqrt(n * p * (1.0 - p))
    count = round(rng.gauss(mean, sd))
    if count < 0:
        count = 0
    if count > n:
        count = n
    return count

class Model:
    def __init__(self, seed):
        self.D = 40
        self.N = 50
        self.m = 0.04
        self.u = 0.0
        self.s = 0.0
        self.h = 0.5
        self.p0 = 0.5
        self.rng = random.Random(seed)
        self.clear_walls()
        self.reset()

    def reset(self, seed=None):
        if seed is not None:
            self.rng.seed(seed)
        self.p = [self.p0] * self.D
        self.gen = 0

    def seed_left(self):
        self.p = [0.0] * self.D
        for i in range(3):
            self.p[i] = 1.0

    def clear_walls(self):
        self.barrier = [False] * (self.D - 1)

    def toggle_wall(self, b):
        self.barrier[b] = not self.barrier[b]

    def step(self):
        two_n = 2 * self.N
        new_p = []
        for x in self.p:
            x = select(x, self.s, self.h)
            x = mutate(x, self.u)
            new_p.append(x)
        new_p = migrate(new_p, self.m, self.barrier)
        for i in range(self.D):
            new_p[i] = binomial(self.rng, two_n, new_p[i]) / two_n
        self.p = new_p
        self.gen += 1

    def mean_p(self):
        return sum(self.p) / self.D

    def fst(self):
        p_bar = self.mean_p()
        denominator = p_bar * (1.0 - p_bar)
        if denominator < 1e-9:
            return None
        total = 0.0
        for x in self.p:
            total += (x - p_bar) ** 2
        var = total / self.D
        return var / denominator

    def nm_per_side(self):
        return self.N * self.m / 2

    def group_means(self):
        if True not in self.barrier:
            return None
        means = []
        total = self.p[0]
        count = 1
        for i in range(1, self.D):
            if self.barrier[i - 1]:
                means.append(total / count)
                total = 0.0
                count = 0
            total += self.p[i]
            count += 1
        means.append(total / count)
        return means

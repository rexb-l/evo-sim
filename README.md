# Stepping-stone evolution

An interactive population-genetics simulator built with pygame. It models one gene with two alleles (A and a) across a line of 40 patches, where each patch exchanges migrants only with its neighbours (a one-dimensional stepping-stone model). You can watch drift, selection, mutation and migration play out over time, and add walls between patches to see what isolation does.

## What it shows

Each generation, every patch goes through four steps:

1. **Selection**: diploid fitnesses are AA = 1 + s, Aa = 1 + hs, aa = 1.
2. **Mutation**: A and a mutate into each other at rate u.
3. **Migration**: each patch swaps a fraction m/2 with each neighbour, unless a wall blocks that boundary.
4. **Drift**: the next generation's allele count is a binomial sample of 2N gene copies.

The main plot is a history: each row is one generation, each column is a patch, and the colour shows the frequency of A. Below it the app shows the mean frequency, F_ST (how much the patches differ from each other), Nm, and the mean frequency of each group of patches separated by walls.

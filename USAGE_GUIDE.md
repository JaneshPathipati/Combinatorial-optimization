# Combinatorial Optimization Framework - Usage Guide

## Quick Start

### 1. Basic Web Interface Usage

Start the server:
```bash
cd combinatorial_app/backend
python app.py
```

Open `combinatorial_app/frontend/index.html` in your browser and interact with the visual interface.

### 2. Running Benchmarks

Quick benchmark on small problems:
```bash
cd combinatorial_app/backend
python benchmark.py
```

### 3. Generating Test Data

Create sample datasets:
```bash
cd combinatorial_app/backend
python datasets.py
```

## Advanced Usage

### Custom Problem Instances

#### Creating Knapsack Problem

```python
from problems import KnapsackProblem
from solvers import get_solver

# Define problem
weights = [10, 20, 30, 40, 50]
values = [60, 100, 120, 160, 200]
capacity = 80

problem = KnapsackProblem(weights, values, capacity)

# Solve with different strategies
for solver_name in ['greedy', 'dp', 'branch_and_bound']:
    solver = get_solver(solver_name, time_limit=10.0)
    state, value, info = solver.solve(problem)

    print(f"\n{solver_name}:")
    print(f"  Selected items: {state}")
    print(f"  Total value: {value}")
    print(f"  Time: {info['time_elapsed']:.4f}s")
    print(f"  Nodes explored: {info['nodes_explored']}")
```

#### Creating TSP Problem

```python
from problems import TSPProblem
import numpy as np

# Random distance matrix
n_cities = 8
distances = np.random.rand(n_cities, n_cities) * 100
distances = (distances + distances.T) / 2  # Make symmetric
np.fill_diagonal(distances, 0)

problem = TSPProblem(distances.tolist())

# Solve
solver = get_solver('greedy')
tour, length = solver.solve(problem)

print(f"Tour: {tour}")
print(f"Length: {length:.2f}")
```

#### Creating Graph Matching Problem

```python
from problems import GraphMatchingProblem

# Cost matrix for bipartite matching
cost_matrix = [
    [4, 6, 8, 5],
    [7, 9, 5, 6],
    [6, 8, 7, 4],
    [5, 7, 6, 8]
]

problem = GraphMatchingProblem(cost_matrix, maximize=True)

# Solve with Hungarian algorithm
solver = get_solver('dp')  # Uses Hungarian internally
matching, total_cost = solver.solve(problem)

print(f"Matching: {matching}")
print(f"Total cost: {total_cost}")
```

### Comprehensive Benchmarking

```python
from benchmark import BenchmarkRunner
from datasets import generate_test_suite
from visualizer import BenchmarkVisualizer

# Generate test suite
test_suite = generate_test_suite(sizes=[10, 15, 20])

# Create benchmark runner
runner = BenchmarkRunner(time_limit=60.0)

# Run all tests
results_df = runner.run_benchmark_suite(
    test_suite,
    solvers=['greedy', 'dp', 'backtracking', 'branch_and_bound', 'divide_and_conquer']
)

# Print report
print(runner.generate_comparison_report())

# Export results
runner.export_results(output_dir='results')

# Generate visualizations
viz = BenchmarkVisualizer(output_dir='results/plots')
viz.create_full_report(results_df)
```

### Loading and Using Datasets

```python
from datasets import BenchmarkLoader

loader = BenchmarkLoader(data_dir='data')

# Create sample datasets if not exists
loader.create_sample_datasets()

# List available datasets
print("Available datasets:")
for name in loader.list_datasets():
    print(f"  - {name}")

# Load a specific dataset
data = loader.load_dataset('ks_medium')

# Create and solve problem
from problems import create_problem
from solvers import get_solver

problem = create_problem('knapsack', data)
solver = get_solver('branch_and_bound')
state, value, info = solver.solve(problem)

print(f"Solution value: {value}")
```

### Custom Dataset Generation

```python
from datasets import DatasetGenerator

# Generate custom knapsack instance
knapsack_data = DatasetGenerator.generate_knapsack(
    n_items=30,
    capacity_ratio=0.6,
    value_range=(10, 200),
    weight_range=(5, 100),
    seed=12345
)

# Generate custom TSP instance with coordinates
tsp_data = DatasetGenerator.generate_tsp(
    n_cities=20,
    grid_size=500,
    euclidean=True,
    seed=12345
)

# Generate custom matching instance
matching_data = DatasetGenerator.generate_graph_matching(
    n_rows=12,
    n_cols=15,
    value_range=(1, 100),
    seed=12345
)
```

### Configuration Management

```python
import yaml

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Access settings
solver_config = config['solvers']
time_limit = solver_config['default_time_limit']
available_solvers = solver_config['available']

print(f"Default time limit: {time_limit}s")
print(f"Available solvers: {available_solvers}")

# Modify and save
config['benchmark']['time_limit'] = 120.0
with open('config.yaml', 'w') as f:
    yaml.dump(config, f)
```

### Custom Visualization

```python
from visualizer import BenchmarkVisualizer
import pandas as pd

# Load results
df = pd.read_csv('results/benchmark_results_20241003_120000.csv')

# Create visualizer
viz = BenchmarkVisualizer(output_dir='custom_plots')

# Individual plots
viz.plot_performance_comparison(df, metric='time_elapsed')
viz.plot_scaling_analysis(df)
viz.plot_quality_vs_time(df)
viz.plot_heatmap(df, metric='nodes_explored')

# Custom plot
import matplotlib.pyplot as plt

success_df = df[df['success'] == True]
for solver in success_df['solver'].unique():
    solver_data = success_df[success_df['solver'] == solver]
    plt.plot(solver_data['problem_size'],
            solver_data['time_elapsed'],
            marker='o', label=solver)

plt.xlabel('Problem Size')
plt.ylabel('Time (s)')
plt.legend()
plt.title('Custom Scaling Plot')
plt.savefig('custom_plots/my_plot.png', dpi=300)
```

### REST API Usage

Using `curl`:

```bash
# Solve knapsack problem
curl -X POST http://localhost:5000/solve \
  -H "Content-Type: application/json" \
  -d '{
    "problem_type": "knapsack",
    "solver": "branch_and_bound",
    "problem_params": {
      "weights": [10, 20, 30, 40, 50],
      "values": [60, 100, 120, 160, 200],
      "capacity": 80
    },
    "time_limit": 10.0
  }'

# Solve TSP problem
curl -X POST http://localhost:5000/solve \
  -H "Content-Type: application/json" \
  -d '{
    "problem_type": "tsp",
    "solver": "greedy",
    "problem_params": {
      "distance_matrix": [[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]
    }
  }'

# Solve graph matching problem
curl -X POST http://localhost:5000/solve \
  -H "Content-Type: application/json" \
  -d '{
    "problem_type": "graph_matching",
    "solver": "dp",
    "problem_params": {
      "cost_matrix": [[4,6,8],[7,9,5],[6,8,7]],
      "maximize": true
    }
  }'
```

Using Python `requests`:

```python
import requests
import json

url = "http://localhost:5000/solve"

payload = {
    "problem_type": "knapsack",
    "solver": "dp",
    "problem_params": {
        "weights": [10, 20, 30],
        "values": [60, 100, 120],
        "capacity": 50
    }
}

response = requests.post(url, json=payload)
result = response.json()

print(f"Selected items: {result['state']}")
print(f"Total value: {result['value']}")
print(f"Time: {result['info']['time_elapsed']}s")
```

## Tips and Tricks

### 1. Solver Selection

- **Need optimal solution?** Use DP or Branch & Bound
- **Need fast approximation?** Use Greedy
- **Small problem (<15 elements)?** Any solver works
- **Large problem (>50 elements)?** Stick to Greedy or DP

### 2. Performance Optimization

```python
# Use time limits for exhaustive searches
solver = get_solver('backtracking', time_limit=30.0)

# Enable local search for greedy
from solvers import GreedySolver
solver = GreedySolver(local_search=True)

# Use memoization for DP
from solvers import DPSolver
solver = DPSolver(use_memoization=True)
```

### 3. Batch Processing

```python
# Process multiple problems
problems = [
    ('knapsack', {'weights': [1,2,3], 'values': [1,2,3], 'capacity': 5}),
    ('tsp', {'distance_matrix': [[0,1,2],[1,0,3],[2,3,0]]}),
]

results = []
for prob_type, params in problems:
    problem = create_problem(prob_type, params)
    solver = get_solver('greedy')
    state, value, info = solver.solve(problem)
    results.append((prob_type, value, info['time_elapsed']))

for prob_type, value, time in results:
    print(f"{prob_type}: value={value:.2f}, time={time:.4f}s")
```

### 4. Error Handling

```python
try:
    solver = get_solver('invalid_solver')
except ValueError as e:
    print(f"Error: {e}")

try:
    problem = create_problem('unknown_problem', {})
except ValueError as e:
    print(f"Error: {e}")
```

## Common Issues

**Issue**: "Module not found" errors
**Solution**: Ensure you're in the virtual environment and ran `pip install -r requirements.txt`

**Issue**: Slow performance on large problems
**Solution**: Use Greedy solver or set time limits for exact solvers

**Issue**: Memory errors
**Solution**: Reduce problem size or use algorithms with lower space complexity (Greedy instead of DP)

**Issue**: Import errors in backend
**Solution**: Run scripts from the `backend/` directory or adjust Python path

## Examples

See `combinatorial_app/backend/benchmark.py` for comprehensive usage examples.

Run example benchmarks:
```bash
cd combinatorial_app/backend
python -c "from benchmark import run_quick_benchmark; run_quick_benchmark()"
```

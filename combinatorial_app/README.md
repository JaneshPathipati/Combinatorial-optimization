# Combinatorial Optimization: Multi-Strategy Framework

A comprehensive framework for solving combinatorial optimization problems using multiple algorithmic strategies with performance benchmarking and visualization capabilities.

## Features

### Problems Supported
- **Knapsack Problem (0/1)**: Select items to maximize value within weight capacity
- **Traveling Salesman Problem (TSP)**: Find shortest tour visiting all cities
- **Graph Matching Problem**: Maximum weight bipartite matching (Hungarian algorithm)

### Solver Strategies
- **Greedy**: Fast heuristic approach with optional local search
- **Dynamic Programming**: Optimal solution with memoization
- **Backtracking**: Exhaustive search with intelligent pruning
- **Branch & Bound**: Tree search with tight bounds for pruning
- **Divide & Conquer**: Recursive problem decomposition

### Advanced Features
- 🎯 **Performance Benchmarking**: Compare solver strategies across different problem sizes
- 📊 **Visualization**: Generate charts comparing time, quality, and scalability
- 📦 **Dataset Generation**: Create random test instances with configurable parameters
- 🔬 **Real-world Datasets**: Load and test on standard benchmark problems
- ⚙️ **Configuration System**: YAML-based configuration for experiments
- 📈 **Export Results**: JSON, CSV, and HTML report generation

## Project Structure

```
combinatorial_app/
├── backend/
│   ├── app.py              # Flask REST API server
│   ├── solvers.py          # Solver strategy implementations
│   ├── problems.py         # Problem class definitions (Knapsack, TSP, Graph Matching)
│   ├── datasets.py         # Dataset generators and loaders
│   ├── benchmark.py        # Performance benchmarking utilities
│   └── visualizer.py       # Visualization and report generation
├── frontend/
│   ├── index.html          # Interactive web interface
│   ├── styles.css          # CSS styling
│   └── app.js              # Frontend logic and visualization
├── data/                   # Benchmark datasets (auto-generated)
├── results/                # Benchmark results and plots
│   └── plots/              # Generated visualization charts
├── config.yaml             # Framework configuration
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run the Backend Server

```bash
cd backend
python app.py
```

The server will start on `http://localhost:5000`

### Step 4: Open the Frontend

Simply open `frontend/index.html` in your web browser.

**Option 1: Direct Open**
- Navigate to the `frontend` folder
- Double-click `index.html`

**Option 2: Using Python HTTP Server (Alternative)**
```bash
cd frontend
python -m http.server 8000
```
Then open `http://localhost:8000` in your browser.

## Usage Guide

### Web Interface

#### Knapsack Problem
1. Select "Knapsack Problem" from the dropdown
2. Enter comma-separated weights (e.g., `10, 20, 30`)
3. Enter comma-separated values (e.g., `60, 100, 120`)
4. Enter capacity (e.g., `50`)
5. Choose a solver algorithm
6. Click "Solve Problem"

#### TSP Problem
1. Select "Traveling Salesman Problem" from the dropdown
2. Choose number of cities (3-10 recommended)
3. Click "Generate Random Matrix" or manually enter distances
4. Choose a solver algorithm
5. Click "Solve Problem"

### Command Line Benchmarking

Run comprehensive benchmarks and generate visualizations:

```bash
cd backend
python benchmark.py
```

This will:
- Run all solvers on multiple problem types and sizes
- Generate performance comparison reports
- Export results to CSV/JSON
- Create visualization charts

### Generate Sample Datasets

```bash
cd backend
python datasets.py
```

Creates sample datasets in `data/` directory for testing.

### Custom Benchmarking

```python
from benchmark import BenchmarkRunner
from datasets import DatasetGenerator

# Create runner
runner = BenchmarkRunner(time_limit=30.0)

# Generate test problem
test_suite = {
    'knapsack_20': {
        'type': 'knapsack',
        'params': DatasetGenerator.generate_knapsack(20, seed=42)
    }
}

# Run benchmarks
results = runner.run_benchmark_suite(test_suite)

# Generate report
print(runner.generate_comparison_report())

# Export results
runner.export_results()
```

### Visualization

```python
from visualizer import BenchmarkVisualizer
import pandas as pd

# Load results
df = pd.read_csv('results/benchmark_results_XXX.csv')

# Create visualizer
viz = BenchmarkVisualizer()

# Generate all plots
viz.create_full_report(df)
```

## API Endpoint

### POST `/solve`

**Request:**
```json
{
  "problem_type": "knapsack",
  "solver": "dp",
  "problem_params": {
    "weights": [10, 20, 30],
    "values": [60, 100, 120],
    "capacity": 50
  },
  "time_limit": 5.0
}
```

**Response:**
```json
{
  "state": [1, 1, 0],
  "value": 160.0,
  "info": {
    "time_elapsed": 0.0023,
    "nodes_explored": 0,
    "iterations": 0
  }
}
```

## Algorithm Details

### Knapsack Problem

| Algorithm | Approach | Time Complexity | Optimality | Best For |
|-----------|----------|----------------|------------|----------|
| **Greedy** | Value/weight ratio + local search | O(n log n) | Approximate | Large instances, quick results |
| **DP** | Table-based with memoization | O(n × capacity) | Optimal | Medium instances, exact solution |
| **Backtracking** | Exhaustive search with pruning | O(2ⁿ) worst | Optimal | Small instances (<20 items) |
| **Branch & Bound** | Tree search with fractional bounds | O(2ⁿ) worst, better avg | Optimal | Small-medium instances |
| **Divide & Conquer** | Split items, distribute capacity | O(n × capacity²) | Approximate | Specific problem structures |

### Traveling Salesman Problem

| Algorithm | Approach | Time Complexity | Optimality | Best For |
|-----------|----------|----------------|------------|----------|
| **Greedy** | Nearest neighbor + 2-opt | O(n²) | Approximate | Large instances (>15 cities) |
| **DP** | Held-Karp with bitmask | O(n² × 2ⁿ) | Optimal | Small instances (≤20 cities) |
| **Backtracking** | All permutations with pruning | O(n!) worst | Optimal | Tiny instances (≤10 cities) |
| **Branch & Bound** | MST-based lower bounds | O(n!) worst, better avg | Optimal | Small-medium instances |
| **Divide & Conquer** | Greedy + 2-opt improvement | O(n² × k) k=iterations | Approximate | Large instances |

### Graph Matching Problem

| Algorithm | Approach | Time Complexity | Optimality | Best For |
|-----------|----------|----------------|------------|----------|
| **Greedy** | Sequential best edge selection | O(n² log n) | Approximate | Quick approximation |
| **DP** | Bitmask DP for small instances | O(n × 2ⁿ) | Optimal | Small instances (≤15 nodes) |
| **Hungarian** | Optimal assignment algorithm | O(n³) | Optimal | All instances |
| **Backtracking** | All assignments with pruning | O(n!) worst | Optimal | Small instances |
| **Branch & Bound** | Delegates to Hungarian | O(n³) | Optimal | All instances |

## Performance Tips & Best Practices

### Problem Size Guidelines

**Knapsack:**
- **Small (≤15 items)**: All algorithms work well
- **Medium (16-50 items)**: Use DP, Branch & Bound, or Greedy
- **Large (>50 items)**: Use Greedy with local search

**TSP:**
- **Tiny (≤8 cities)**: All algorithms feasible
- **Small (9-12 cities)**: DP (Held-Karp), Branch & Bound
- **Medium (13-20 cities)**: Greedy with 2-opt, Branch & Bound (with time limit)
- **Large (>20 cities)**: Greedy with 2-opt only

**Graph Matching:**
- **Small (≤15 nodes)**: All algorithms work
- **Medium-Large (>15 nodes)**: Use Hungarian algorithm (DP/Branch & Bound delegate to it)

### Configuration

Edit `config.yaml` to customize:
- Solver parameters (time limits, local search, memoization)
- Dataset generation settings
- Benchmark configuration
- Visualization preferences

### Benchmarking Strategy

1. **Quick Test**: Run on small instances to verify correctness
2. **Scaling Analysis**: Test with increasing problem sizes
3. **Quality vs Speed**: Compare greedy vs exact methods
4. **Time Limits**: Set appropriate limits for exhaustive searches

## Technologies & Dependencies

**Backend:**
- **Flask**: Web framework and REST API
- **NumPy**: Numerical computations and array operations
- **Pandas**: Data manipulation and analysis
- **Matplotlib**: Chart generation
- **Seaborn**: Statistical visualizations
- **PyYAML**: Configuration management
- **SciPy**: Scientific computing utilities
- **NetworkX**: Graph algorithms (future extensions)

**Frontend:**
- **HTML5**: Structure and semantics
- **CSS3**: Responsive design and styling
- **Vanilla JavaScript**: Interactive UI logic
- **Canvas API**: TSP tour visualization

## Key Algorithms Implemented

### Optimization Techniques
- **Greedy Heuristics**: Value/weight ratios, nearest neighbor, best edge selection
- **Dynamic Programming**: Bottom-up tables, bitmask DP, Held-Karp algorithm
- **Backtracking**: DFS with pruning, constraint propagation
- **Branch & Bound**: Upper/lower bounds, fractional relaxation, MST bounds
- **Divide & Conquer**: Problem decomposition, subproblem merging, 2-opt local search

### Specific Algorithms
- **Hungarian Algorithm**: O(n³) optimal bipartite matching
- **Held-Karp Algorithm**: O(n² × 2ⁿ) optimal TSP for small instances
- **2-opt Local Search**: Tour improvement heuristic
- **Fractional Knapsack Bound**: Upper bound for branch & bound

## License

This project is provided as-is for educational purposes.

## Troubleshooting

**CORS Error:**
- Ensure Flask backend is running on port 5000
- Check that flask-cors is installed

**Module Import Errors:**
- Verify you're in the virtual environment
- Run `pip install -r requirements.txt` again

**Frontend Not Connecting:**
- Confirm backend is running at `http://localhost:5000`
- Check browser console for errors

---

Enjoy optimizing! 🎯



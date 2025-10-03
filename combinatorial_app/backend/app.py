"""
Flask Backend Server for Combinatorial Optimization App

Exposes REST API endpoint /solve that accepts problem specifications
and returns optimal solutions using various solver strategies.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import traceback
import os

from solvers import get_solver
from problems import create_problem
from datasets import dataset_loader
from benchmark import benchmark_runner

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

# Get the frontend directory path
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')


@app.route('/solve', methods=['POST'])
def solve():
    """
    Main solver endpoint
    
    Expected JSON payload:
    {
        "problem_type": "knapsack" or "tsp",
        "solver": "greedy", "dp", "backtracking", or "branch_and_bound",
        "problem_params": {
            // For knapsack: "weights", "values", "capacity"
            // For TSP: "distance_matrix"
        },
        "time_limit": optional float (seconds)
    }
    
    Returns JSON:
    {
        "state": solution state (selected items or tour),
        "value": objective value,
        "info": {
            "time_elapsed": float,
            "nodes_explored": int,
            "iterations": int
        }
    }
    """
    try:
        # Parse request JSON
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        problem_type = data.get('problem_type')
        solver_name = data.get('solver')
        problem_params = data.get('problem_params')
        time_limit = data.get('time_limit')
        
        # Validate inputs
        if not problem_type:
            return jsonify({'error': 'problem_type is required'}), 400
        
        if not solver_name:
            return jsonify({'error': 'solver is required'}), 400
        
        if not problem_params:
            return jsonify({'error': 'problem_params is required'}), 400
        
        # Create problem instance
        problem = create_problem(problem_type, problem_params)
        
        # Get solver
        solver = get_solver(solver_name, time_limit)
        
        # Solve the problem
        state, value, info = solver.solve(problem)
        
        # Return result
        return jsonify({
            'state': state if isinstance(state, list) else state.tolist(),
            'value': float(value),
            'info': info
        })
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    
    except Exception as e:
        # Log the full error for debugging
        print(f"Error occurred: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


@app.route('/datasets', methods=['GET'])
def list_datasets():
    """List all available benchmark datasets"""
    try:
        problem_type = request.args.get('problem_type')
        datasets = dataset_loader.list_datasets(problem_type)
        return jsonify(datasets), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/datasets/<problem_type>/<dataset_name>', methods=['GET'])
def get_dataset(problem_type, dataset_name):
    """Get a specific dataset"""
    try:
        dataset = dataset_loader.get_dataset(problem_type, dataset_name)
        info = dataset_loader.get_dataset_info(problem_type, dataset_name)
        return jsonify({'dataset': dataset, 'info': info}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/benchmark/single', methods=['POST'])
def run_single_benchmark():
    """Run a single benchmark test"""
    try:
        data = request.get_json()
        
        problem_type = data.get('problem_type')
        dataset_name = data.get('dataset_name')
        solver_name = data.get('solver')
        time_limit = data.get('time_limit')
        
        if not all([problem_type, dataset_name, solver_name]):
            return jsonify({'error': 'Missing required parameters'}), 400
        
        result = benchmark_runner.run_single_benchmark(
            problem_type, dataset_name, solver_name, time_limit
        )
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Benchmark error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/benchmark/compare', methods=['POST'])
def run_comparison_benchmark():
    """Compare multiple solvers on the same dataset"""
    try:
        data = request.get_json()
        
        problem_type = data.get('problem_type')
        dataset_name = data.get('dataset_name')
        solvers = data.get('solvers')
        time_limit = data.get('time_limit')
        
        if not all([problem_type, dataset_name]):
            return jsonify({'error': 'Missing required parameters'}), 400
        
        result = benchmark_runner.run_comparison_benchmark(
            problem_type, dataset_name, solvers, time_limit
        )
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Comparison error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/benchmark/batch', methods=['POST'])
def run_batch_benchmark():
    """Run benchmarks across multiple datasets"""
    try:
        data = request.get_json()
        
        problem_type = data.get('problem_type')
        datasets = data.get('datasets')
        solvers = data.get('solvers')
        time_limit = data.get('time_limit')
        
        if not problem_type:
            return jsonify({'error': 'problem_type is required'}), 400
        
        result = benchmark_runner.run_batch_benchmark(
            problem_type, datasets, solvers, time_limit
        )
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Batch benchmark error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/')
def index():
    """Serve the frontend HTML page"""
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static frontend files (CSS, JS, etc.)"""
    return send_from_directory(FRONTEND_DIR, path)


if __name__ == '__main__':
    print("=" * 60)
    print("Combinatorial Optimization Server Starting...")
    print("=" * 60)
    print("\nEndpoints:")
    print("  GET  /                          - Frontend web interface")
    print("  POST /solve                     - Solve optimization problems")
    print("  GET  /datasets                  - List available datasets")
    print("  GET  /datasets/<type>/<name>    - Get specific dataset")
    print("  POST /benchmark/single          - Run single benchmark")
    print("  POST /benchmark/compare         - Compare multiple solvers")
    print("  POST /benchmark/batch           - Batch benchmarking")
    print("  GET  /health                    - Health check")
    print("\nSupported Problems:")
    print("  - Knapsack (0/1)")
    print("  - Traveling Salesman Problem (TSP)")
    print("  - Graph Matching (Bipartite)")
    print("\nAlgorithms:")
    print("  - Greedy | DP | Backtracking | Branch & Bound | Divide & Conquer")
    print("\nOpen http://localhost:5000 in your browser")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)



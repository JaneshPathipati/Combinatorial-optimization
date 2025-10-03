"""
Performance Benchmarking System

Compares solver performance across multiple datasets and algorithms,
providing detailed statistics and analysis.
"""

import time
from typing import Dict, List, Any, Tuple
import numpy as np

from solvers import get_solver
from problems import create_problem
from datasets import dataset_loader


class BenchmarkRunner:
    """Runs and analyzes algorithm performance benchmarks"""
    
    def __init__(self):
        """Initialize benchmark runner"""
        self.results = []
    
    def run_single_benchmark(self, problem_type: str, dataset_name: str, 
                            solver_name: str, time_limit: float = None) -> Dict[str, Any]:
        """
        Run a single benchmark test
        
        Args:
            problem_type: Type of problem
            dataset_name: Dataset identifier
            solver_name: Solver algorithm name
            time_limit: Optional time limit
            
        Returns:
            Benchmark result dictionary
        """
        try:
            # Load dataset
            dataset = dataset_loader.get_dataset(problem_type, dataset_name)
            
            # Create problem instance
            problem_params = {}
            if problem_type == 'knapsack':
                problem_params = {
                    'weights': dataset['weights'],
                    'values': dataset['values'],
                    'capacity': dataset['capacity']
                }
            elif problem_type == 'tsp':
                problem_params = {
                    'distance_matrix': dataset['distance_matrix']
                }
            elif problem_type == 'graph_matching':
                problem_params = {
                    'cost_matrix': dataset['cost_matrix'],
                    'maximize': dataset.get('maximize', True)
                }
            
            problem = create_problem(problem_type, problem_params)
            
            # Get solver
            solver = get_solver(solver_name, time_limit)
            
            # Run solver
            start_time = time.time()
            state, value, info = solver.solve(problem)
            end_time = time.time()
            
            result = {
                'problem_type': problem_type,
                'dataset_name': dataset_name,
                'dataset_label': dataset.get('name', dataset_name),
                'solver': solver_name,
                'value': float(value),
                'time_elapsed': end_time - start_time,
                'nodes_explored': info.get('nodes_explored', 0),
                'success': True,
                'state': state if isinstance(state, list) else state.tolist() if hasattr(state, 'tolist') else str(state)
            }
            
            return result
            
        except Exception as e:
            return {
                'problem_type': problem_type,
                'dataset_name': dataset_name,
                'solver': solver_name,
                'success': False,
                'error': str(e),
                'time_elapsed': 0,
                'value': 0
            }
    
    def run_comparison_benchmark(self, problem_type: str, dataset_name: str,
                                solvers: List[str] = None, time_limit: float = None) -> Dict[str, Any]:
        """
        Compare multiple solvers on the same dataset
        
        Args:
            problem_type: Type of problem
            dataset_name: Dataset identifier
            solvers: List of solver names (default: all solvers)
            time_limit: Optional time limit per solver
            
        Returns:
            Comparison results with statistics
        """
        if solvers is None:
            solvers = ['greedy', 'dp', 'backtracking', 'branch_and_bound', 'divide_and_conquer']
        
        results = []
        for solver_name in solvers:
            result = self.run_single_benchmark(problem_type, dataset_name, solver_name, time_limit)
            results.append(result)
        
        # Analyze results
        successful_results = [r for r in results if r.get('success', False)]
        
        if not successful_results:
            return {
                'problem_type': problem_type,
                'dataset_name': dataset_name,
                'results': results,
                'analysis': {'error': 'No successful solver runs'}
            }
        
        # Find best solution
        if problem_type in ['knapsack', 'graph_matching']:
            # Maximization problems
            best_value = max(r['value'] for r in successful_results)
        else:  # TSP - minimization
            best_value = min(r['value'] for r in successful_results)
        
        # Find fastest solver
        fastest_time = min(r['time_elapsed'] for r in successful_results)
        fastest_solver = next(r['solver'] for r in successful_results 
                             if r['time_elapsed'] == fastest_time)
        
        # Quality metrics
        analysis = {
            'best_value': best_value,
            'fastest_time': fastest_time,
            'fastest_solver': fastest_solver,
            'optimal_solvers': [r['solver'] for r in successful_results 
                               if abs(r['value'] - best_value) < 1e-6],
            'solver_rankings': self._rank_solvers(successful_results, problem_type)
        }
        
        return {
            'problem_type': problem_type,
            'dataset_name': dataset_name,
            'results': results,
            'analysis': analysis
        }
    
    def run_batch_benchmark(self, problem_type: str, datasets: List[str] = None,
                           solvers: List[str] = None, time_limit: float = None) -> Dict[str, Any]:
        """
        Run benchmarks across multiple datasets
        
        Args:
            problem_type: Type of problem
            datasets: List of dataset names (default: all available)
            solvers: List of solver names (default: all solvers)
            time_limit: Optional time limit per solver
            
        Returns:
            Batch benchmark results with aggregate statistics
        """
        if datasets is None:
            datasets = dataset_loader.list_datasets(problem_type)[problem_type]
        
        if solvers is None:
            solvers = ['greedy', 'dp', 'backtracking', 'branch_and_bound', 'divide_and_conquer']
        
        all_comparisons = []
        for dataset_name in datasets:
            comparison = self.run_comparison_benchmark(problem_type, dataset_name, solvers, time_limit)
            all_comparisons.append(comparison)
        
        # Aggregate statistics
        aggregate_stats = self._compute_aggregate_stats(all_comparisons, solvers)
        
        return {
            'problem_type': problem_type,
            'datasets_tested': len(datasets),
            'solvers_tested': solvers,
            'comparisons': all_comparisons,
            'aggregate_statistics': aggregate_stats
        }
    
    def _rank_solvers(self, results: List[Dict], problem_type: str) -> List[Dict[str, Any]]:
        """Rank solvers by performance"""
        rankings = []
        
        for result in results:
            score = 0
            
            # Quality score (normalized)
            if problem_type in ['knapsack', 'graph_matching']:
                best_val = max(r['value'] for r in results)
                quality = result['value'] / best_val if best_val > 0 else 0
            else:  # TSP
                best_val = min(r['value'] for r in results if r['value'] > 0)
                quality = best_val / result['value'] if result['value'] > 0 else 0
            
            # Speed score (normalized)
            total_time = sum(r['time_elapsed'] for r in results)
            speed = 1 - (result['time_elapsed'] / total_time) if total_time > 0 else 0
            
            # Combined score (60% quality, 40% speed)
            score = 0.6 * quality + 0.4 * speed
            
            rankings.append({
                'solver': result['solver'],
                'quality_score': round(quality * 100, 2),
                'speed_score': round(speed * 100, 2),
                'overall_score': round(score * 100, 2),
                'value': result['value'],
                'time': result['time_elapsed']
            })
        
        rankings.sort(key=lambda x: x['overall_score'], reverse=True)
        return rankings
    
    def _compute_aggregate_stats(self, comparisons: List[Dict], solvers: List[str]) -> Dict[str, Any]:
        """Compute aggregate statistics across multiple benchmarks"""
        stats = {}
        
        for solver in solvers:
            solver_results = []
            for comp in comparisons:
                for result in comp['results']:
                    if result.get('solver') == solver and result.get('success'):
                        solver_results.append(result)
            
            if solver_results:
                times = [r['time_elapsed'] for r in solver_results]
                nodes = [r.get('nodes_explored', 0) for r in solver_results]
                
                stats[solver] = {
                    'total_runs': len(solver_results),
                    'avg_time': round(np.mean(times), 4),
                    'std_time': round(np.std(times), 4),
                    'min_time': round(min(times), 4),
                    'max_time': round(max(times), 4),
                    'avg_nodes': round(np.mean(nodes), 2),
                    'success_rate': round(len(solver_results) / len(comparisons) * 100, 2)
                }
        
        # Overall winner
        if stats:
            winner = min(stats.items(), key=lambda x: x[1]['avg_time'])
            stats['overall_fastest'] = winner[0]
            
            most_reliable = max(stats.items(), key=lambda x: x[1]['success_rate'])
            stats['most_reliable'] = most_reliable[0]
        
        return stats


# Global benchmark runner instance
benchmark_runner = BenchmarkRunner()

"""
Dataset Loader for Combinatorial Optimization Problems

Provides real-world benchmark datasets for testing solvers:
- Knapsack problems from OR-Library
- TSP problems (TSPLIB-style)
- Graph Matching problems
"""

import numpy as np
from typing import Dict, List, Any, Tuple
import json
import os


class DatasetLoader:
    """Loads and manages benchmark datasets"""
    
    def __init__(self):
        """Initialize dataset loader"""
        self.datasets_dir = os.path.join(os.path.dirname(__file__), 'benchmark_data')
        os.makedirs(self.datasets_dir, exist_ok=True)
        self._initialize_datasets()
    
    def _initialize_datasets(self):
        """Create sample benchmark datasets if they don't exist"""
        
        # Knapsack datasets
        self.knapsack_datasets = {
            'small': {
                'name': 'Small Knapsack (10 items)',
                'weights': [23, 31, 29, 44, 53, 38, 63, 85, 89, 82],
                'values': [92, 57, 49, 68, 60, 43, 67, 84, 87, 72],
                'capacity': 165
            },
            'medium': {
                'name': 'Medium Knapsack (20 items)',
                'weights': [95, 4, 60, 32, 23, 72, 80, 62, 65, 46,
                           55, 12, 8, 36, 90, 14, 18, 40, 25, 73],
                'values': [55, 10, 47, 5, 4, 50, 8, 61, 85, 87,
                          45, 38, 12, 65, 77, 40, 23, 35, 60, 72],
                'capacity': 269
            },
            'large': {
                'name': 'Large Knapsack (50 items)',
                'weights': list(np.random.randint(5, 100, 50)),
                'values': list(np.random.randint(10, 120, 50)),
                'capacity': 1000
            }
        }
        
        # TSP datasets (small instances)
        self.tsp_datasets = {
            'cities_5': {
                'name': 'TSP 5 Cities',
                'distance_matrix': [
                    [0, 20, 42, 35, 12],
                    [20, 0, 30, 34, 10],
                    [42, 30, 0, 12, 24],
                    [35, 34, 12, 0, 28],
                    [12, 10, 24, 28, 0]
                ]
            },
            'cities_8': {
                'name': 'TSP 8 Cities',
                'distance_matrix': self._generate_symmetric_matrix(8, 10, 50)
            },
            'cities_10': {
                'name': 'TSP 10 Cities',
                'distance_matrix': self._generate_symmetric_matrix(10, 15, 60)
            },
            'cities_15': {
                'name': 'TSP 15 Cities (Challenge)',
                'distance_matrix': self._generate_symmetric_matrix(15, 20, 100)
            }
        }
        
        # Graph Matching datasets
        self.graph_matching_datasets = {
            'small_4x4': {
                'name': 'Bipartite Matching 4x4',
                'cost_matrix': [
                    [90, 75, 75, 80],
                    [35, 85, 55, 65],
                    [125, 95, 90, 105],
                    [45, 110, 95, 115]
                ],
                'maximize': True
            },
            'medium_6x6': {
                'name': 'Bipartite Matching 6x6',
                'cost_matrix': [
                    [82, 83, 69, 92, 78, 85],
                    [77, 37, 49, 92, 11, 69],
                    [91, 71, 38, 60, 89, 77],
                    [74, 82, 64, 67, 75, 80],
                    [90, 78, 65, 89, 70, 88],
                    [86, 76, 58, 77, 84, 79]
                ],
                'maximize': True
            },
            'large_8x8': {
                'name': 'Bipartite Matching 8x8',
                'cost_matrix': np.random.randint(10, 100, (8, 8)).tolist(),
                'maximize': True
            }
        }
    
    def _generate_symmetric_matrix(self, size: int, min_dist: int, max_dist: int) -> List[List[int]]:
        """Generate a symmetric distance matrix"""
        matrix = np.zeros((size, size), dtype=int)
        for i in range(size):
            for j in range(i + 1, size):
                dist = np.random.randint(min_dist, max_dist)
                matrix[i][j] = dist
                matrix[j][i] = dist
        return matrix.tolist()
    
    def get_dataset(self, problem_type: str, dataset_name: str) -> Dict[str, Any]:
        """
        Get a specific dataset
        
        Args:
            problem_type: 'knapsack', 'tsp', or 'graph_matching'
            dataset_name: Name of the dataset
            
        Returns:
            Dataset dictionary with problem parameters
        """
        if problem_type == 'knapsack':
            if dataset_name not in self.knapsack_datasets:
                raise ValueError(f"Unknown knapsack dataset: {dataset_name}")
            return self.knapsack_datasets[dataset_name]
        
        elif problem_type == 'tsp':
            if dataset_name not in self.tsp_datasets:
                raise ValueError(f"Unknown TSP dataset: {dataset_name}")
            return self.tsp_datasets[dataset_name]
        
        elif problem_type == 'graph_matching':
            if dataset_name not in self.graph_matching_datasets:
                raise ValueError(f"Unknown graph matching dataset: {dataset_name}")
            return self.graph_matching_datasets[dataset_name]
        
        else:
            raise ValueError(f"Unknown problem type: {problem_type}")
    
    def list_datasets(self, problem_type: str = None) -> Dict[str, List[str]]:
        """
        List all available datasets
        
        Args:
            problem_type: Optional filter by problem type
            
        Returns:
            Dictionary of problem types and their available datasets
        """
        all_datasets = {
            'knapsack': list(self.knapsack_datasets.keys()),
            'tsp': list(self.tsp_datasets.keys()),
            'graph_matching': list(self.graph_matching_datasets.keys())
        }
        
        if problem_type:
            return {problem_type: all_datasets.get(problem_type, [])}
        
        return all_datasets
    
    def get_dataset_info(self, problem_type: str, dataset_name: str) -> Dict[str, Any]:
        """Get metadata about a dataset"""
        dataset = self.get_dataset(problem_type, dataset_name)
        
        info = {
            'name': dataset.get('name', dataset_name),
            'problem_type': problem_type,
            'dataset_name': dataset_name
        }
        
        if problem_type == 'knapsack':
            info['num_items'] = len(dataset['weights'])
            info['capacity'] = dataset['capacity']
            info['total_weight'] = sum(dataset['weights'])
            info['total_value'] = sum(dataset['values'])
        
        elif problem_type == 'tsp':
            info['num_cities'] = len(dataset['distance_matrix'])
        
        elif problem_type == 'graph_matching':
            matrix = dataset['cost_matrix']
            info['dimensions'] = f"{len(matrix)}x{len(matrix[0])}"
            info['maximize'] = dataset.get('maximize', True)
        
        return info


# Global dataset loader instance
dataset_loader = DatasetLoader()

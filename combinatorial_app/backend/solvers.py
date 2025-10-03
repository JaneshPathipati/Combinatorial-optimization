"""
Combinatorial Optimization Solvers

This module implements five solver strategies:
- Greedy: Fast heuristic approach with look-ahead
- Dynamic Programming: Optimal solution with memoization
- Backtracking: Exhaustive search with intelligent pruning
- Branch and Bound: Intelligent tree search with tight bounds
- Divide and Conquer: Recursive problem decomposition
"""

import time
from typing import Any, Dict, Tuple


class Solver:
    """Base class for all solver strategies"""
    
    def __init__(self, time_limit: float = None):
        """
        Initialize solver with optional time limit
        
        Args:
            time_limit: Maximum time allowed for solving (seconds)
        """
        self.time_limit = time_limit
        self.start_time = None
        self.info = {
            'iterations': 0,
            'nodes_explored': 0,
            'time_elapsed': 0
        }
    
    def is_time_exceeded(self) -> bool:
        """Check if time limit has been exceeded"""
        if self.time_limit is None:
            return False
        return (time.time() - self.start_time) > self.time_limit
    
    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve the given problem
        
        Args:
            problem: Problem instance to solve
            
        Returns:
            Tuple of (state, value, info)
        """
        raise NotImplementedError("Subclasses must implement solve()")


class GreedySolver(Solver):
    """Greedy algorithm solver - fast heuristic with optional local search"""

    def __init__(self, time_limit: float = None, local_search: bool = True):
        """
        Initialize greedy solver

        Args:
            time_limit: Maximum time allowed
            local_search: If True, apply local search improvement
        """
        super().__init__(time_limit)
        self.local_search = local_search

    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve using greedy approach with optional improvement

        For Knapsack: Pick items by value-to-weight ratio
        For TSP: Nearest neighbor with 2-opt
        For Graph Matching: Best edge selection
        """
        self.start_time = time.time()
        self.info = {'iterations': 0, 'nodes_explored': 0, 'time_elapsed': 0}

        state, value = problem.greedy_solve()

        # Apply local search improvement if enabled
        if self.local_search and hasattr(problem, 'local_search'):
            state, value = problem.local_search(state, value, self)

        self.info['time_elapsed'] = time.time() - self.start_time
        return state, value, self.info


class DPSolver(Solver):
    """Dynamic Programming solver - optimal with memoization"""

    def __init__(self, time_limit: float = None, use_memoization: bool = True):
        """
        Initialize DP solver

        Args:
            time_limit: Maximum time allowed
            use_memoization: Use memoization for state reuse
        """
        super().__init__(time_limit)
        self.use_memoization = use_memoization

    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve using dynamic programming with memoization

        For Knapsack: Classic DP table with space optimization
        For TSP: Held-Karp algorithm (optimal for small instances)
        For Graph Matching: Bitmask DP
        """
        self.start_time = time.time()
        self.info = {'iterations': 0, 'nodes_explored': 0, 'time_elapsed': 0}

        state, value = problem.dp_solve()

        self.info['time_elapsed'] = time.time() - self.start_time
        return state, value, self.info


class BacktrackingSolver(Solver):
    """Backtracking solver - exhaustive search with pruning"""
    
    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve using backtracking
        
        Explores all possible solutions with early termination
        """
        self.start_time = time.time()
        self.info = {'iterations': 0, 'nodes_explored': 0, 'time_elapsed': 0}
        
        state, value = problem.backtracking_solve(self)
        
        self.info['time_elapsed'] = time.time() - self.start_time
        return state, value, self.info


class BranchAndBoundSolver(Solver):
    """Branch and Bound solver - intelligent tree search with bounds"""

    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve using branch and bound

        Uses upper bounds to prune branches that cannot improve solution
        """
        self.start_time = time.time()
        self.info = {'iterations': 0, 'nodes_explored': 0, 'time_elapsed': 0}

        state, value = problem.branch_and_bound_solve(self)

        self.info['time_elapsed'] = time.time() - self.start_time
        return state, value, self.info


class DivideAndConquerSolver(Solver):
    """Divide and Conquer solver - breaks problem into subproblems"""

    def solve(self, problem: Any) -> Tuple[Any, float, Dict]:
        """
        Solve using divide and conquer

        Recursively divides problem into smaller subproblems
        """
        self.start_time = time.time()
        self.info = {'iterations': 0, 'nodes_explored': 0, 'time_elapsed': 0}

        state, value = problem.divide_and_conquer_solve(self)

        self.info['time_elapsed'] = time.time() - self.start_time
        return state, value, self.info


def get_solver(solver_name: str, time_limit: float = None) -> Solver:
    """
    Factory function to get solver by name

    Args:
        solver_name: One of 'greedy', 'dp', 'backtracking', 'branch_and_bound', 'divide_and_conquer'
        time_limit: Optional time limit in seconds

    Returns:
        Solver instance
    """
    solvers = {
        'greedy': GreedySolver,
        'dp': DPSolver,
        'backtracking': BacktrackingSolver,
        'branch_and_bound': BranchAndBoundSolver,
        'divide_and_conquer': DivideAndConquerSolver
    }

    if solver_name not in solvers:
        raise ValueError(f"Unknown solver: {solver_name}")

    return solvers[solver_name](time_limit)



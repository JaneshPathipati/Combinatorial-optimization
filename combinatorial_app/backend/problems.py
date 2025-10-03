"""
Combinatorial Optimization Problems

This module implements two classic problems:
- Knapsack Problem: Select items to maximize value within weight capacity
- Traveling Salesman Problem (TSP): Find shortest tour visiting all cities
"""

import numpy as np
from typing import List, Tuple, Dict, Any


class KnapsackProblem:
    """
    0/1 Knapsack Problem
    
    Given items with weights and values, select subset that maximizes
    total value without exceeding capacity.
    """
    
    def __init__(self, weights: List[int], values: List[int], capacity: int):
        """
        Initialize knapsack problem
        
        Args:
            weights: List of item weights
            values: List of item values
            capacity: Maximum weight capacity
        """
        self.weights = np.array(weights)
        self.values = np.array(values)
        self.capacity = capacity
        self.n = len(weights)
    
    def greedy_solve(self) -> Tuple[List[int], float]:
        """
        Greedy solution: Pick items by value-to-weight ratio
        
        Returns:
            Tuple of (selected_items, total_value)
        """
        # Calculate value-to-weight ratios
        ratios = [(i, self.values[i] / self.weights[i]) for i in range(self.n)]
        ratios.sort(key=lambda x: x[1], reverse=True)
        
        selected = [0] * self.n
        total_weight = 0
        total_value = 0
        
        for idx, _ in ratios:
            if total_weight + self.weights[idx] <= self.capacity:
                selected[idx] = 1
                total_weight += self.weights[idx]
                total_value += self.values[idx]
        
        return selected, float(total_value)
    
    def dp_solve(self) -> Tuple[List[int], float]:
        """
        Dynamic programming solution: Optimal solution
        
        Returns:
            Tuple of (selected_items, total_value)
        """
        # Create DP table
        dp = np.zeros((self.n + 1, self.capacity + 1))
        
        # Fill table
        for i in range(1, self.n + 1):
            for w in range(self.capacity + 1):
                # Don't take item i-1
                dp[i][w] = dp[i-1][w]
                
                # Take item i-1 if possible
                if self.weights[i-1] <= w:
                    dp[i][w] = max(dp[i][w], 
                                   dp[i-1][w - self.weights[i-1]] + self.values[i-1])
        
        # Backtrack to find selected items
        selected = [0] * self.n
        w = self.capacity
        for i in range(self.n, 0, -1):
            if dp[i][w] != dp[i-1][w]:
                selected[i-1] = 1
                w -= self.weights[i-1]
        
        return selected, float(dp[self.n][self.capacity])
    
    def backtracking_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Backtracking solution: Exhaustive search with pruning
        
        Args:
            solver: Solver instance with time limit and info tracking
            
        Returns:
            Tuple of (selected_items, total_value)
        """
        best_value = [0]
        best_state = [[0] * self.n]
        
        def backtrack(idx: int, current_weight: int, current_value: int, current_state: List[int]):
            solver.info['nodes_explored'] += 1
            
            # Check time limit
            if solver.is_time_exceeded():
                return
            
            # Base case: processed all items
            if idx == self.n:
                if current_value > best_value[0]:
                    best_value[0] = current_value
                    best_state[0] = current_state.copy()
                return
            
            # Pruning: skip if over capacity
            if current_weight > self.capacity:
                return
            
            # Try including item idx
            current_state[idx] = 1
            backtrack(idx + 1, 
                     current_weight + self.weights[idx],
                     current_value + self.values[idx],
                     current_state)
            
            # Try excluding item idx
            current_state[idx] = 0
            backtrack(idx + 1, current_weight, current_value, current_state)
        
        backtrack(0, 0, 0, [0] * self.n)
        return best_state[0], float(best_value[0])
    
    def branch_and_bound_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Branch and bound solution: Intelligent search with bounds

        Args:
            solver: Solver instance with time limit and info tracking

        Returns:
            Tuple of (selected_items, total_value)
        """
        best_value = [0]
        best_state = [[0] * self.n]

        def upper_bound(idx: int, current_weight: int, current_value: int) -> float:
            """Calculate upper bound using fractional knapsack"""
            if current_weight >= self.capacity:
                return 0

            ub = current_value
            remaining_capacity = self.capacity - current_weight

            for i in range(idx, self.n):
                if self.weights[i] <= remaining_capacity:
                    ub += self.values[i]
                    remaining_capacity -= self.weights[i]
                else:
                    # Fractional item
                    ub += self.values[i] * (remaining_capacity / self.weights[i])
                    break

            return ub

        def branch_bound(idx: int, current_weight: int, current_value: int, current_state: List[int]):
            solver.info['nodes_explored'] += 1

            # Check time limit
            if solver.is_time_exceeded():
                return

            # Base case
            if idx == self.n:
                if current_value > best_value[0]:
                    best_value[0] = current_value
                    best_state[0] = current_state.copy()
                return

            # Pruning: check upper bound
            ub = upper_bound(idx, current_weight, current_value)
            if ub <= best_value[0]:
                return

            # Try including item idx
            if current_weight + self.weights[idx] <= self.capacity:
                current_state[idx] = 1
                branch_bound(idx + 1,
                           current_weight + self.weights[idx],
                           current_value + self.values[idx],
                           current_state)
                current_state[idx] = 0

            # Try excluding item idx
            branch_bound(idx + 1, current_weight, current_value, current_state)

        branch_bound(0, 0, 0, [0] * self.n)
        return best_state[0], float(best_value[0])

    def divide_and_conquer_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Divide and conquer solution: Split items and merge results

        Args:
            solver: Solver instance with time limit and info tracking

        Returns:
            Tuple of (selected_items, total_value)
        """
        solver.info['nodes_explored'] += 1

        # Base case: small problem, use DP
        if self.n <= 10:
            return self.dp_solve()

        # Divide: split items into two halves
        mid = self.n // 2

        # Conquer: solve subproblems with capacity distribution
        best_value = 0
        best_state = [0] * self.n

        # Try different capacity distributions
        for cap1 in range(self.capacity + 1):
            cap2 = self.capacity - cap1

            # Solve first half
            sub1 = KnapsackProblem(
                self.weights[:mid].tolist(),
                self.values[:mid].tolist(),
                cap1
            )
            state1, val1 = sub1.dp_solve()

            # Solve second half
            sub2 = KnapsackProblem(
                self.weights[mid:].tolist(),
                self.values[mid:].tolist(),
                cap2
            )
            state2, val2 = sub2.dp_solve()

            # Combine
            total_val = val1 + val2
            if total_val > best_value:
                best_value = total_val
                best_state = state1 + state2

        return best_state, float(best_value)


class TSPProblem:
    """
    Traveling Salesman Problem (TSP)
    
    Find the shortest tour that visits all cities exactly once and returns
    to the starting city.
    """
    
    def __init__(self, distance_matrix: List[List[float]]):
        """
        Initialize TSP problem
        
        Args:
            distance_matrix: n x n matrix of distances between cities
        """
        self.distances = np.array(distance_matrix)
        self.n = len(distance_matrix)
    
    def tour_length(self, tour: List[int]) -> float:
        """Calculate total tour length"""
        length = 0
        for i in range(len(tour) - 1):
            length += self.distances[tour[i]][tour[i+1]]
        length += self.distances[tour[-1]][tour[0]]  # Return to start
        return length
    
    def greedy_solve(self) -> Tuple[List[int], float]:
        """
        Greedy nearest neighbor heuristic
        
        Returns:
            Tuple of (tour, tour_length)
        """
        tour = [0]  # Start at city 0
        unvisited = set(range(1, self.n))
        
        while unvisited:
            current = tour[-1]
            nearest = min(unvisited, key=lambda city: self.distances[current][city])
            tour.append(nearest)
            unvisited.remove(nearest)
        
        return tour, self.tour_length(tour)
    
    def dp_solve(self) -> Tuple[List[int], float]:
        """
        Held-Karp dynamic programming algorithm
        
        Returns:
            Tuple of (tour, tour_length)
        """
        # For small TSP instances (n <= 20)
        if self.n > 20:
            # Fall back to greedy for large instances
            return self.greedy_solve()
        
        # DP state: dp[mask][i] = min cost to visit cities in mask ending at i
        dp = {}
        parent = {}
        
        # Base case: start at city 0
        for i in range(1, self.n):
            mask = (1 << 0) | (1 << i)
            dp[(mask, i)] = self.distances[0][i]
            parent[(mask, i)] = 0
        
        # Fill DP table
        for mask_size in range(2, self.n):
            for mask in range(1 << self.n):
                if bin(mask).count('1') != mask_size + 1:
                    continue
                if not (mask & 1):  # Must include city 0
                    continue
                
                for last in range(1, self.n):
                    if not (mask & (1 << last)):
                        continue
                    
                    prev_mask = mask & ~(1 << last)
                    
                    for prev in range(self.n):
                        if not (prev_mask & (1 << prev)) or prev == last:
                            continue
                        
                        cost = dp.get((prev_mask, prev), float('inf')) + self.distances[prev][last]
                        
                        if (mask, last) not in dp or cost < dp[(mask, last)]:
                            dp[(mask, last)] = cost
                            parent[(mask, last)] = prev
        
        # Find best ending city
        full_mask = (1 << self.n) - 1
        min_cost = float('inf')
        last_city = -1
        
        for i in range(1, self.n):
            cost = dp.get((full_mask, i), float('inf')) + self.distances[i][0]
            if cost < min_cost:
                min_cost = cost
                last_city = i
        
        # Reconstruct tour
        tour = []
        mask = full_mask
        current = last_city
        
        while current != -1:
            tour.append(current)
            if (mask, current) in parent:
                next_city = parent[(mask, current)]
                mask = mask & ~(1 << current)
                current = next_city
            else:
                break
        
        tour.reverse()
        if not tour or tour[0] != 0:
            tour.insert(0, 0)
        
        return tour, min_cost
    
    def backtracking_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Backtracking solution: Try all permutations with pruning
        
        Args:
            solver: Solver instance with time limit and info tracking
            
        Returns:
            Tuple of (tour, tour_length)
        """
        best_length = [float('inf')]
        best_tour = [[]]
        
        def backtrack(tour: List[int], current_length: float, unvisited: set):
            solver.info['nodes_explored'] += 1
            
            # Check time limit
            if solver.is_time_exceeded():
                return
            
            # Pruning: abandon if already worse than best
            if current_length >= best_length[0]:
                return
            
            # Base case: all cities visited
            if not unvisited:
                total = current_length + self.distances[tour[-1]][tour[0]]
                if total < best_length[0]:
                    best_length[0] = total
                    best_tour[0] = tour.copy()
                return
            
            # Try each unvisited city
            for city in list(unvisited):
                new_length = current_length + self.distances[tour[-1]][city]
                tour.append(city)
                unvisited.remove(city)
                
                backtrack(tour, new_length, unvisited)
                
                unvisited.add(city)
                tour.pop()
        
        backtrack([0], 0, set(range(1, self.n)))
        return best_tour[0] if best_tour[0] else [0], best_length[0]
    
    def branch_and_bound_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Branch and bound with MST-based lower bound
        
        Args:
            solver: Solver instance with time limit and info tracking
            
        Returns:
            Tuple of (tour, tour_length)
        """
        best_length = [float('inf')]
        best_tour = [[]]
        
        def lower_bound(tour: List[int], unvisited: set, current_length: float) -> float:
            """Estimate lower bound using MST of unvisited cities"""
            if not unvisited:
                return current_length + self.distances[tour[-1]][tour[0]]
            
            # Simple lower bound: current + min edges from last city
            lb = current_length
            if tour:
                lb += min(self.distances[tour[-1]][city] for city in unvisited)
            
            return lb
        
        def branch_bound(tour: List[int], current_length: float, unvisited: set):
            solver.info['nodes_explored'] += 1
            
            # Check time limit
            if solver.is_time_exceeded():
                return
            
            # Base case
            if not unvisited:
                total = current_length + self.distances[tour[-1]][tour[0]]
                if total < best_length[0]:
                    best_length[0] = total
                    best_tour[0] = tour.copy()
                return
            
            # Pruning: check lower bound
            lb = lower_bound(tour, unvisited, current_length)
            if lb >= best_length[0]:
                return
            
            # Branch on unvisited cities
            for city in list(unvisited):
                new_length = current_length + self.distances[tour[-1]][city]
                
                tour.append(city)
                unvisited.remove(city)
                
                branch_bound(tour, new_length, unvisited)
                
                unvisited.add(city)
                tour.pop()
        
        branch_bound([0], 0, set(range(1, self.n)))
        return best_tour[0] if best_tour[0] else [0], best_length[0]

    def divide_and_conquer_solve(self, solver: Any) -> Tuple[List[int], float]:
        """
        Divide and conquer for TSP: Split cities into regions and merge

        Args:
            solver: Solver instance with time limit and info tracking

        Returns:
            Tuple of (tour, tour_length)
        """
        solver.info['nodes_explored'] += 1

        # Base case: small problem
        if self.n <= 8:
            return self.dp_solve()

        # Use greedy for large instances as D&C approximation
        # Divide cities geographically would require coordinates
        # For distance matrix, use greedy with local optimization
        tour, length = self.greedy_solve()

        # Apply 2-opt local search improvement
        improved = True
        while improved:
            improved = False
            for i in range(1, len(tour) - 1):
                for j in range(i + 1, len(tour)):
                    # Try reversing tour[i:j]
                    new_tour = tour[:i] + tour[i:j][::-1] + tour[j:]
                    new_length = self.tour_length(new_tour)
                    if new_length < length:
                        tour = new_tour
                        length = new_length
                        improved = True
                        break
                if improved:
                    break

        return tour, length


class GraphMatchingProblem:
    """
    Graph Matching Problem

    Find maximum weight matching in a bipartite graph using
    Hungarian algorithm or maximum cardinality matching.
    """

    def __init__(self, cost_matrix: List[List[float]], maximize: bool = True):
        """
        Initialize graph matching problem

        Args:
            cost_matrix: n x m cost matrix for bipartite matching
            maximize: If True, maximize matching; if False, minimize
        """
        self.cost_matrix = np.array(cost_matrix, dtype=float)
        self.n, self.m = self.cost_matrix.shape
        self.maximize = maximize

        # Convert to minimization problem if needed
        if maximize:
            self.working_matrix = np.max(self.cost_matrix) - self.cost_matrix
        else:
            self.working_matrix = self.cost_matrix.copy()

    def greedy_solve(self) -> Tuple[List[Tuple[int, int]], float]:
        """
        Greedy matching: Pick best edges sequentially

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        matrix = self.working_matrix.copy()
        matching = []
        total_cost = 0
        matched_rows = set()
        matched_cols = set()

        # Flatten and sort by cost
        edges = []
        for i in range(self.n):
            for j in range(self.m):
                edges.append((matrix[i, j], i, j))
        edges.sort()

        for cost, i, j in edges:
            if i not in matched_rows and j not in matched_cols:
                matching.append((i, j))
                matched_rows.add(i)
                matched_cols.add(j)
                total_cost += self.cost_matrix[i, j] if self.maximize else cost

        return matching, float(total_cost)

    def dp_solve(self) -> Tuple[List[Tuple[int, int]], float]:
        """
        DP-based matching using bitmask for small problems

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        # For small problems only (n <= 15)
        if self.n > 15 or self.m > 15:
            return self.hungarian_solve()

        n, m = min(self.n, self.m), max(self.n, self.m)
        if self.n > self.m:
            matrix = self.working_matrix.T
        else:
            matrix = self.working_matrix

        # DP[mask] = (min_cost, last_assigned_column)
        dp = {0: (0, [])}

        for row in range(n):
            new_dp = {}
            for mask, (cost, assignments) in dp.items():
                for col in range(m):
                    if not (mask & (1 << col)):
                        new_mask = mask | (1 << col)
                        new_cost = cost + matrix[row, col]
                        new_assignments = assignments + [(row, col)]

                        if new_mask not in new_dp or new_cost < new_dp[new_mask][0]:
                            new_dp[new_mask] = (new_cost, new_assignments)
            dp = new_dp

        # Find best complete matching
        best_cost = float('inf')
        best_matching = []
        for mask, (cost, assignments) in dp.items():
            if len(assignments) == n and cost < best_cost:
                best_cost = cost
                best_matching = assignments

        # Convert back if transposed
        if self.n > self.m:
            best_matching = [(j, i) for i, j in best_matching]

        total = sum(self.cost_matrix[i, j] for i, j in best_matching)
        return best_matching, float(total)

    def hungarian_solve(self) -> Tuple[List[Tuple[int, int]], float]:
        """
        Hungarian algorithm for optimal assignment

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        matrix = self.working_matrix.copy()
        n, m = matrix.shape

        # Ensure square matrix
        size = max(n, m)
        if n < size or m < size:
            padded = np.full((size, size), np.max(matrix) * 10)
            padded[:n, :m] = matrix
            matrix = padded

        # Step 1: Subtract row minima
        matrix = matrix - matrix.min(axis=1, keepdims=True)

        # Step 2: Subtract column minima
        matrix = matrix - matrix.min(axis=0, keepdims=True)

        # Step 3-6: Iterative covering and augmentation
        max_iterations = size * 2
        for _ in range(max_iterations):
            # Find zero cover
            marked_rows = set()
            marked_cols = set()
            assignments = {}

            # Greedy assignment on zeros
            for i in range(size):
                for j in range(size):
                    if matrix[i, j] == 0 and i not in assignments and j not in marked_cols:
                        assignments[i] = j
                        marked_cols.add(j)

            if len(assignments) == size:
                break

            # Mark unassigned rows
            for i in range(size):
                if i not in assignments:
                    marked_rows.add(i)

            # Mark columns with zeros in marked rows
            changed = True
            while changed:
                changed = False
                for i in marked_rows:
                    for j in range(size):
                        if matrix[i, j] == 0 and j not in marked_cols:
                            marked_cols.add(j)
                            changed = True
                            # Mark rows assigned to these columns
                            for row, col in assignments.items():
                                if col == j and row not in marked_rows:
                                    marked_rows.add(row)
                                    changed = True

            # Find minimum uncovered value
            unmarked_rows = [i for i in range(size) if i not in marked_rows]
            unmarked_cols = [j for j in range(size) if j not in marked_cols]

            if unmarked_rows and unmarked_cols:
                min_val = np.min(matrix[np.ix_(unmarked_rows, unmarked_cols)])

                # Subtract from uncovered, add to double-covered
                for i in unmarked_rows:
                    matrix[i, :] -= min_val
                for j in marked_cols:
                    matrix[:, j] += min_val

        # Extract final assignment
        final_assignment = {}
        for i in range(size):
            for j in range(size):
                if matrix[i, j] == 0 and i not in final_assignment and all(
                    final_assignment.get(k) != j for k in final_assignment
                ):
                    final_assignment[i] = j
                    break

        # Filter valid assignments
        matching = [(i, j) for i, j in final_assignment.items() if i < n and j < m]
        total_cost = sum(self.cost_matrix[i, j] for i, j in matching)

        return matching, float(total_cost)

    def backtracking_solve(self, solver: Any) -> Tuple[List[Tuple[int, int]], float]:
        """
        Backtracking for matching: Try all assignments

        Args:
            solver: Solver instance

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        best_cost = [float('inf')]
        best_matching = [[]]

        def backtrack(row: int, current_matching: List, current_cost: float, used_cols: set):
            solver.info['nodes_explored'] += 1

            if solver.is_time_exceeded():
                return

            if row == self.n:
                if current_cost < best_cost[0]:
                    best_cost[0] = current_cost
                    best_matching[0] = current_matching.copy()
                return

            for col in range(self.m):
                if col not in used_cols:
                    new_cost = current_cost + self.working_matrix[row, col]
                    if new_cost < best_cost[0]:  # Prune
                        current_matching.append((row, col))
                        used_cols.add(col)

                        backtrack(row + 1, current_matching, new_cost, used_cols)

                        used_cols.remove(col)
                        current_matching.pop()

        backtrack(0, [], 0, set())

        total = sum(self.cost_matrix[i, j] for i, j in best_matching[0])
        return best_matching[0], float(total)

    def branch_and_bound_solve(self, solver: Any) -> Tuple[List[Tuple[int, int]], float]:
        """
        Branch and bound for matching

        Args:
            solver: Solver instance

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        # Use Hungarian algorithm as it's optimal and efficient
        return self.hungarian_solve()

    def divide_and_conquer_solve(self, solver: Any) -> Tuple[List[Tuple[int, int]], float]:
        """
        Divide and conquer: Not naturally applicable, use Hungarian

        Args:
            solver: Solver instance

        Returns:
            Tuple of (matching_edges, total_cost)
        """
        return self.hungarian_solve()


def create_problem(problem_type: str, params: Dict) -> Any:
    """
    Factory function to create problem instances

    Args:
        problem_type: One of 'knapsack', 'tsp', 'graph_matching'
        params: Dictionary of problem parameters

    Returns:
        Problem instance
    """
    if problem_type == 'knapsack':
        return KnapsackProblem(
            weights=params['weights'],
            values=params['values'],
            capacity=params['capacity']
        )
    elif problem_type == 'tsp':
        return TSPProblem(
            distance_matrix=params['distance_matrix']
        )
    elif problem_type == 'graph_matching':
        return GraphMatchingProblem(
            cost_matrix=params['cost_matrix'],
            maximize=params.get('maximize', True)
        )
    else:
        raise ValueError(f"Unknown problem type: {problem_type}")



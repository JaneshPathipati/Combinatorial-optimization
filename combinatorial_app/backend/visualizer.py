"""
Visualization utilities for benchmark results

Provides tools to:
- Create performance comparison charts
- Plot time vs problem size scaling
- Generate quality vs time trade-off plots
- Export visualizations in multiple formats
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
import os


# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")


class BenchmarkVisualizer:
    """Create visualizations from benchmark results"""

    def __init__(self, output_dir: str = 'results/plots'):
        """
        Initialize visualizer

        Args:
            output_dir: Directory to save plots
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # Color scheme for solvers
        self.colors = {
            'greedy': '#FF6B6B',
            'dp': '#4ECDC4',
            'backtracking': '#45B7D1',
            'branch_and_bound': '#FFA07A',
            'divide_and_conquer': '#98D8C8'
        }

    def plot_performance_comparison(self, results_df: pd.DataFrame,
                                   metric: str = 'time_elapsed',
                                   save_path: Optional[str] = None):
        """
        Create bar chart comparing solver performance

        Args:
            results_df: DataFrame with benchmark results
            metric: Metric to compare (time_elapsed, objective_value, nodes_explored)
            save_path: Path to save plot (optional)
        """
        # Filter successful runs
        success_df = results_df[results_df['success'] == True].copy()

        if success_df.empty:
            print("No successful runs to plot")
            return

        # Group by solver
        grouped = success_df.groupby('solver')[metric].agg(['mean', 'std']).reset_index()

        # Create plot
        fig, ax = plt.subplots(figsize=(10, 6))

        x_pos = np.arange(len(grouped))
        colors = [self.colors.get(s, '#333333') for s in grouped['solver']]

        bars = ax.bar(x_pos, grouped['mean'], yerr=grouped['std'],
                     color=colors, alpha=0.8, capsize=5)

        ax.set_xlabel('Solver Strategy', fontsize=12, fontweight='bold')
        ax.set_ylabel(metric.replace('_', ' ').title(), fontsize=12, fontweight='bold')
        ax.set_title(f'Solver Performance Comparison: {metric.replace("_", " ").title()}',
                    fontsize=14, fontweight='bold')
        ax.set_xticks(x_pos)
        ax.set_xticklabels(grouped['solver'], rotation=45, ha='right')
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}',
                   ha='center', va='bottom', fontsize=9)

        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(self.output_dir, f'comparison_{metric}.png')

        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to: {save_path}")
        plt.close()

    def plot_scaling_analysis(self, results_df: pd.DataFrame,
                             save_path: Optional[str] = None):
        """
        Plot how solvers scale with problem size

        Args:
            results_df: DataFrame with benchmark results
            save_path: Path to save plot
        """
        success_df = results_df[results_df['success'] == True].copy()

        if success_df.empty or 'problem_size' not in success_df.columns:
            print("Insufficient data for scaling analysis")
            return

        # Create plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

        # Time vs Size
        for solver in success_df['solver'].unique():
            solver_data = success_df[success_df['solver'] == solver]
            grouped = solver_data.groupby('problem_size')['time_elapsed'].mean()

            ax1.plot(grouped.index, grouped.values,
                    marker='o', linewidth=2, label=solver,
                    color=self.colors.get(solver, '#333333'))

        ax1.set_xlabel('Problem Size', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Average Time (seconds)', fontsize=12, fontweight='bold')
        ax1.set_title('Time Complexity Scaling', fontsize=14, fontweight='bold')
        ax1.legend()
        ax1.grid(alpha=0.3)
        ax1.set_yscale('log')

        # Nodes Explored vs Size
        for solver in success_df['solver'].unique():
            solver_data = success_df[success_df['solver'] == solver]
            grouped = solver_data.groupby('problem_size')['nodes_explored'].mean()

            if grouped.max() > 0:  # Only plot if nodes were tracked
                ax2.plot(grouped.index, grouped.values,
                        marker='s', linewidth=2, label=solver,
                        color=self.colors.get(solver, '#333333'))

        ax2.set_xlabel('Problem Size', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Average Nodes Explored', fontsize=12, fontweight='bold')
        ax2.set_title('Search Space Scaling', fontsize=14, fontweight='bold')
        ax2.legend()
        ax2.grid(alpha=0.3)
        ax2.set_yscale('log')

        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(self.output_dir, 'scaling_analysis.png')

        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to: {save_path}")
        plt.close()

    def plot_quality_vs_time(self, results_df: pd.DataFrame,
                            save_path: Optional[str] = None):
        """
        Plot solution quality vs computation time trade-off

        Args:
            results_df: DataFrame with benchmark results
            save_path: Path to save plot
        """
        success_df = results_df[results_df['success'] == True].copy()

        if success_df.empty:
            print("No data for quality vs time plot")
            return

        fig, ax = plt.subplots(figsize=(10, 6))

        # Plot each solver
        for solver in success_df['solver'].unique():
            solver_data = success_df[success_df['solver'] == solver]

            ax.scatter(solver_data['time_elapsed'],
                      solver_data['objective_value'],
                      label=solver, s=100, alpha=0.7,
                      color=self.colors.get(solver, '#333333'))

        ax.set_xlabel('Time Elapsed (seconds)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Objective Value', fontsize=12, fontweight='bold')
        ax.set_title('Solution Quality vs Computation Time',
                    fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(alpha=0.3)
        ax.set_xscale('log')

        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(self.output_dir, 'quality_vs_time.png')

        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to: {save_path}")
        plt.close()

    def plot_heatmap(self, results_df: pd.DataFrame,
                    metric: str = 'time_elapsed',
                    save_path: Optional[str] = None):
        """
        Create heatmap of solver performance across problems

        Args:
            results_df: DataFrame with benchmark results
            metric: Metric to visualize
            save_path: Path to save plot
        """
        success_df = results_df[results_df['success'] == True].copy()

        if success_df.empty or 'test_name' not in success_df.columns:
            print("Insufficient data for heatmap")
            return

        # Pivot data
        pivot = success_df.pivot_table(
            values=metric,
            index='solver',
            columns='test_name',
            aggfunc='mean'
        )

        # Create heatmap
        fig, ax = plt.subplots(figsize=(12, 6))

        sns.heatmap(pivot, annot=True, fmt='.3f', cmap='YlOrRd',
                   cbar_kws={'label': metric.replace('_', ' ').title()},
                   ax=ax)

        ax.set_title(f'Solver Performance Heatmap: {metric.replace("_", " ").title()}',
                    fontsize=14, fontweight='bold')
        ax.set_xlabel('Test Case', fontsize=12, fontweight='bold')
        ax.set_ylabel('Solver', fontsize=12, fontweight='bold')

        plt.tight_layout()

        if save_path is None:
            save_path = os.path.join(self.output_dir, f'heatmap_{metric}.png')

        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved plot to: {save_path}")
        plt.close()

    def create_full_report(self, results_df: pd.DataFrame):
        """
        Generate complete visualization report

        Args:
            results_df: DataFrame with benchmark results
        """
        print("Generating visualization report...")

        # Performance comparison
        for metric in ['time_elapsed', 'objective_value', 'nodes_explored']:
            if metric in results_df.columns:
                self.plot_performance_comparison(results_df, metric)

        # Scaling analysis
        if 'problem_size' in results_df.columns:
            self.plot_scaling_analysis(results_df)

        # Quality vs time
        self.plot_quality_vs_time(results_df)

        # Heatmaps
        if 'test_name' in results_df.columns:
            self.plot_heatmap(results_df, 'time_elapsed')
            if 'nodes_explored' in results_df.columns:
                self.plot_heatmap(results_df, 'nodes_explored')

        print(f"\nAll visualizations saved to: {self.output_dir}")


def export_html_report(results_df: pd.DataFrame, output_path: str = 'results/report.html'):
    """
    Export results as interactive HTML report

    Args:
        results_df: DataFrame with results
        output_path: Path to save HTML
    """
    success_df = results_df[results_df['success'] == True].copy()

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Combinatorial Optimization Benchmark Report</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }}
            h1 {{
                color: #333;
                border-bottom: 3px solid #4ECDC4;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #555;
                margin-top: 30px;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                background-color: white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }}
            th {{
                background-color: #4ECDC4;
                color: white;
                font-weight: bold;
            }}
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            tr:hover {{
                background-color: #f0f0f0;
            }}
            .summary {{
                background-color: white;
                padding: 20px;
                border-radius: 5px;
                margin-bottom: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
        </style>
    </head>
    <body>
        <h1>Combinatorial Optimization Benchmark Report</h1>

        <div class="summary">
            <h2>Summary</h2>
            <p><strong>Total Runs:</strong> {len(results_df)}</p>
            <p><strong>Successful Runs:</strong> {len(success_df)}</p>
            <p><strong>Failed Runs:</strong> {len(results_df) - len(success_df)}</p>
        </div>

        <h2>Detailed Results</h2>
        {success_df.to_html(index=False, classes='results-table')}
    </body>
    </html>
    """

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(html_content)

    print(f"HTML report saved to: {output_path}")


if __name__ == '__main__':
    # Example usage
    print("Visualization utilities loaded")

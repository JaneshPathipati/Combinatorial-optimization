/**
 * Combinatorial Optimization App - Frontend JavaScript
 * 
 * Handles user interactions, API calls, and visualizations
 */

// API configuration
const API_BASE = 'http://localhost:5000';
const API_URL = API_BASE + '/solve';

/**
 * Switch between problem type inputs
 */
function switchProblemType() {
    const problemType = document.getElementById('problemType').value;
    const knapsackInputs = document.getElementById('knapsackInputs');
    const tspInputs = document.getElementById('tspInputs');
    const graphMatchingInputs = document.getElementById('graphMatchingInputs');

    // Hide all
    knapsackInputs.style.display = 'none';
    tspInputs.style.display = 'none';
    graphMatchingInputs.style.display = 'none';

    // Show selected
    if (problemType === 'knapsack') {
        knapsackInputs.style.display = 'block';
    } else if (problemType === 'tsp') {
        tspInputs.style.display = 'block';
        generateCityInputs();
    } else if (problemType === 'graph_matching') {
        graphMatchingInputs.style.display = 'block';
        generateMatchingMatrix();
    }

    // Update available datasets
    updateDatasetList();
}

/**
 * Generate matrix input fields for TSP
 */
function generateCityInputs() {
    const numCities = parseInt(document.getElementById('numCities').value) || 5;
    const container = document.getElementById('matrixContainer');

    let html = '<table class="matrix-table"><thead><tr><th></th>';
    
    // Header row
    for (let i = 0; i < numCities; i++) {
        html += `<th>City ${i}</th>`;
    }
    html += '</tr></thead><tbody>';

    // Matrix rows
    for (let i = 0; i < numCities; i++) {
        html += `<tr><th>City ${i}</th>`;
        for (let j = 0; j < numCities; j++) {
            const value = i === j ? 0 : '';
            const disabled = i === j ? 'disabled' : '';
            html += `<td><input type="number" id="dist_${i}_${j}" value="${value}" ${disabled} min="0" step="0.1"></td>`;
        }
        html += '</tr>';
    }

    html += '</tbody></table>';
    container.innerHTML = html;
}

/**
 * Generate random symmetric distance matrix for TSP
 */
function generateRandomMatrix() {
    const numCities = parseInt(document.getElementById('numCities').value) || 5;

    for (let i = 0; i < numCities; i++) {
        for (let j = i + 1; j < numCities; j++) {
            const distance = Math.floor(Math.random() * 50) + 10;
            document.getElementById(`dist_${i}_${j}`).value = distance;
            document.getElementById(`dist_${j}_${i}`).value = distance;
        }
    }
}

/**
 * Parse comma-separated string to array of numbers
 */
function parseNumberArray(str) {
    return str.split(',').map(s => parseFloat(s.trim())).filter(n => !isNaN(n));
}

/**
 * Get distance matrix from input fields
 */
function getDistanceMatrix() {
    const numCities = parseInt(document.getElementById('numCities').value) || 5;
    const matrix = [];

    for (let i = 0; i < numCities; i++) {
        const row = [];
        for (let j = 0; j < numCities; j++) {
            const input = document.getElementById(`dist_${i}_${j}`);
            row.push(parseFloat(input.value) || 0);
        }
        matrix.push(row);
    }

    return matrix;
}

/**
 * Main function to solve the problem
 */
async function solveProblem() {
    // Hide previous results
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';
    document.getElementById('loading').style.display = 'block';

    try {
        // Get form inputs
        const problemType = document.getElementById('problemType').value;
        const solver = document.getElementById('solver').value;
        const timeLimitInput = document.getElementById('timeLimit').value;
        const timeLimit = timeLimitInput ? parseFloat(timeLimitInput) : null;

        let problemParams;

        // Build problem parameters based on type
        if (problemType === 'knapsack') {
            const weights = parseNumberArray(document.getElementById('weights').value);
            const values = parseNumberArray(document.getElementById('values').value);
            const capacity = parseInt(document.getElementById('capacity').value);

            if (weights.length === 0 || values.length === 0) {
                throw new Error('Please enter valid weights and values');
            }

            if (weights.length !== values.length) {
                throw new Error('Weights and values must have the same length');
            }

            if (!capacity || capacity <= 0) {
                throw new Error('Please enter a valid capacity');
            }

            problemParams = { weights, values, capacity };
        } else if (problemType === 'tsp') {
            const distanceMatrix = getDistanceMatrix();
            
            // Validate matrix is symmetric
            for (let i = 0; i < distanceMatrix.length; i++) {
                for (let j = i + 1; j < distanceMatrix.length; j++) {
                    if (distanceMatrix[i][j] !== distanceMatrix[j][i]) {
                        throw new Error('Distance matrix must be symmetric');
                    }
                }
            }

            problemParams = { distance_matrix: distanceMatrix };
        } else if (problemType === 'graph_matching') {
            const costMatrix = getMatchingMatrix();
            problemParams = { cost_matrix: costMatrix, maximize: true };
        }

        // Prepare request payload
        const payload = {
            problem_type: problemType,
            solver: solver,
            problem_params: problemParams,
            time_limit: timeLimit
        };

        // Call API
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Server error');
        }

        const result = await response.json();

        // Display results
        displayResults(problemType, result, problemParams);

    } catch (error) {
        displayError(error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

/**
 * Display solution results
 */
function displayResults(problemType, result, problemParams) {
    const resultsDiv = document.getElementById('results');
    const solutionInfo = document.getElementById('solutionInfo');
    const visualization = document.getElementById('visualization');

    resultsDiv.style.display = 'block';

    // Display solution info
    let infoHTML = '<h3>Solution Summary</h3>';
    infoHTML += `<div class="info-item"><span class="info-label">Objective Value:</span><span class="info-value">${result.value.toFixed(2)}</span></div>`;
    infoHTML += `<div class="info-item"><span class="info-label">Time Elapsed:</span><span class="info-value">${result.info.time_elapsed.toFixed(4)} seconds</span></div>`;
    infoHTML += `<div class="info-item"><span class="info-label">Nodes Explored:</span><span class="info-value">${result.info.nodes_explored}</span></div>`;
    
    solutionInfo.innerHTML = infoHTML;

    // Display visualization
    if (problemType === 'knapsack') {
        visualizeKnapsack(result.state, problemParams, visualization);
    } else if (problemType === 'tsp') {
        visualizeTSP(result.state, problemParams, visualization);
    } else if (problemType === 'graph_matching') {
        visualizeGraphMatching(result.state, problemParams, visualization);
    }
}

/**
 * Visualize Knapsack solution
 */
function visualizeKnapsack(state, params, container) {
    let html = '<h3 style="color: #ffffff; margin-bottom: 15px;">Selected Items</h3><div class="knapsack-items">';

    const { weights, values } = params;
    let totalWeight = 0;
    let totalValue = 0;

    for (let i = 0; i < state.length; i++) {
        const selected = state[i] === 1;
        const className = selected ? 'item selected' : 'item not-selected';
        const status = selected ? '✓ Selected' : '✗ Not Selected';

        if (selected) {
            totalWeight += weights[i];
            totalValue += values[i];
        }

        html += `
            <div class="${className}">
                <div class="item-info">
                    <div class="item-detail"><strong>Item ${i}:</strong> ${status}</div>
                    <div class="item-detail"><strong>Weight:</strong> ${weights[i]}</div>
                    <div class="item-detail"><strong>Value:</strong> ${values[i]}</div>
                </div>
            </div>
        `;
    }

    html += '</div>';
    html += `<div style="margin-top: 20px; padding: 15px; background: #2d2d30; border-radius: 4px; border: 1px solid #3e3e42; color: #ffffff;">`;
    html += `<strong style="color: #ffffff;">Total Weight:</strong> <span style="color: #007acc;">${totalWeight}</span> / ${params.capacity} | `;
    html += `<strong style="color: #ffffff;">Total Value:</strong> <span style="color: #007acc;">${totalValue}</span>`;
    html += `</div>`;

    container.innerHTML = html;
}

/**
 * Visualize TSP solution using Canvas
 */
function visualizeTSP(tour, params, container) {
    const { distance_matrix } = params;
    const numCities = distance_matrix.length;

    let html = '<h3 style="color: #ffffff; margin-bottom: 15px;">Tour Visualization</h3>';
    html += `<canvas id="tspCanvas" width="500" height="400"></canvas>`;
    html += '<div style="margin-top: 15px; padding: 15px; background: #2d2d30; border-radius: 4px; border: 1px solid #3e3e42; color: #ffffff;">';
    html += `<strong style="color: #ffffff;">Tour Order:</strong> <span style="color: #cccccc;">${tour.join(' → ')} → ${tour[0]}</span><br>`;
    html += `<strong style="color: #ffffff;">Tour Length:</strong> <span style="color: #007acc; font-weight: bold;">${calculateTourLength(tour, distance_matrix).toFixed(2)}</span>`;
    html += '</div>';

    container.innerHTML = html;

    // Draw on canvas after it's added to DOM
    setTimeout(() => drawTSPCanvas(tour, numCities), 50);
}

/**
 * Calculate total tour length
 */
function calculateTourLength(tour, distanceMatrix) {
    let length = 0;
    for (let i = 0; i < tour.length - 1; i++) {
        length += distanceMatrix[tour[i]][tour[i + 1]];
    }
    length += distanceMatrix[tour[tour.length - 1]][tour[0]];
    return length;
}

/**
 * Draw TSP tour on canvas
 */
function drawTSPCanvas(tour, numCities) {
    const canvas = document.getElementById('tspCanvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const padding = 50;

    // Clear canvas
    ctx.clearRect(0, 0, width, height);

    // Generate city positions in a circle
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) / 2 - padding;

    const cityPositions = [];
    for (let i = 0; i < numCities; i++) {
        const angle = (2 * Math.PI * i) / numCities - Math.PI / 2;
        const x = centerX + radius * Math.cos(angle);
        const y = centerY + radius * Math.sin(angle);
        cityPositions.push({ x, y });
    }

    // Draw tour path
    ctx.strokeStyle = '#007acc';
    ctx.lineWidth = 2;
    ctx.beginPath();

    for (let i = 0; i < tour.length; i++) {
        const city = tour[i];
        const pos = cityPositions[city];

        if (i === 0) {
            ctx.moveTo(pos.x, pos.y);
        } else {
            ctx.lineTo(pos.x, pos.y);
        }
    }

    // Close the tour
    const firstCity = tour[0];
    ctx.lineTo(cityPositions[firstCity].x, cityPositions[firstCity].y);
    ctx.stroke();

    // Draw cities
    for (let i = 0; i < numCities; i++) {
        const pos = cityPositions[i];

        // City circle
        ctx.fillStyle = '#007acc';
        ctx.beginPath();
        ctx.arc(pos.x, pos.y, 8, 0, 2 * Math.PI);
        ctx.fill();

        // City label
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 14px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(i.toString(), pos.x, pos.y - 20);
    }

    // Highlight start city
    const startPos = cityPositions[tour[0]];
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(startPos.x, startPos.y, 12, 0, 2 * Math.PI);
    ctx.stroke();
}

/**
 * Display error message
 */
function displayError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = `Error: ${message}`;
    errorDiv.style.display = 'block';
}

/**
 * Generate matrix for Graph Matching
 */
function generateMatchingMatrix() {
    const rows = parseInt(document.getElementById('matchingRows').value) || 4;
    const cols = parseInt(document.getElementById('matchingCols').value) || 4;
    const container = document.getElementById('matchingMatrixContainer');

    let html = '<table class="matrix-table"><thead><tr><th></th>';
    
    for (let j = 0; j < cols; j++) {
        html += `<th>R${j}</th>`;
    }
    html += '</tr></thead><tbody>';

    for (let i = 0; i < rows; i++) {
        html += `<tr><th>L${i}</th>`;
        for (let j = 0; j < cols; j++) {
            html += `<td><input type="number" id="match_${i}_${j}" value="0" min="0" step="1"></td>`;
        }
        html += '</tr>';
    }

    html += '</tbody></table>';
    container.innerHTML = html;
}

/**
 * Generate random matching matrix
 */
function generateRandomMatchingMatrix() {
    const rows = parseInt(document.getElementById('matchingRows').value) || 4;
    const cols = parseInt(document.getElementById('matchingCols').value) || 4;

    for (let i = 0; i < rows; i++) {
        for (let j = 0; j < cols; j++) {
            const value = Math.floor(Math.random() * 90) + 10;
            document.getElementById(`match_${i}_${j}`).value = value;
        }
    }
}

/**
 * Get matching matrix from inputs
 */
function getMatchingMatrix() {
    const rows = parseInt(document.getElementById('matchingRows').value) || 4;
    const cols = parseInt(document.getElementById('matchingCols').value) || 4;
    const matrix = [];

    for (let i = 0; i < rows; i++) {
        const row = [];
        for (let j = 0; j < cols; j++) {
            const input = document.getElementById(`match_${i}_${j}`);
            row.push(parseFloat(input.value) || 0);
        }
        matrix.push(row);
    }

    return matrix;
}

/**
 * Toggle dataset mode
 */
async function toggleDatasetMode() {
    const useDataset = document.getElementById('useDataset').checked;
    const datasetSelector = document.getElementById('datasetSelector');

    if (useDataset) {
        datasetSelector.style.display = 'block';
        await updateDatasetList();
    } else {
        datasetSelector.style.display = 'none';
    }
}

/**
 * Update dataset list based on problem type
 */
async function updateDatasetList() {
    const problemType = document.getElementById('problemType').value;
    const selector = document.getElementById('datasetSelector');

    try {
        const response = await fetch(`${API_BASE}/datasets?problem_type=${problemType}`);
        const data = await response.json();

        const datasets = data[problemType] || [];
        selector.innerHTML = '<option value="">Select dataset...</option>';

        datasets.forEach(name => {
            const option = document.createElement('option');
            option.value = name;
            option.textContent = name.replace(/_/g, ' ').toUpperCase();
            selector.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load datasets:', error);
    }
}

/**
 * Load selected dataset
 */
async function loadDataset() {
    const problemType = document.getElementById('problemType').value;
    const datasetName = document.getElementById('datasetSelector').value;

    if (!datasetName) return;

    try {
        const response = await fetch(`${API_BASE}/datasets/${problemType}/${datasetName}`);
        const data = await response.json();
        const dataset = data.dataset;

        // Populate inputs based on problem type
        if (problemType === 'knapsack') {
            document.getElementById('weights').value = dataset.weights.join(', ');
            document.getElementById('values').value = dataset.values.join(', ');
            document.getElementById('capacity').value = dataset.capacity;
        } else if (problemType === 'tsp') {
            const numCities = dataset.distance_matrix.length;
            document.getElementById('numCities').value = numCities;
            generateCityInputs();

            for (let i = 0; i < numCities; i++) {
                for (let j = 0; j < numCities; j++) {
                    const input = document.getElementById(`dist_${i}_${j}`);
                    if (input) input.value = dataset.distance_matrix[i][j];
                }
            }
        } else if (problemType === 'graph_matching') {
            const rows = dataset.cost_matrix.length;
            const cols = dataset.cost_matrix[0].length;
            document.getElementById('matchingRows').value = rows;
            document.getElementById('matchingCols').value = cols;
            generateMatchingMatrix();

            for (let i = 0; i < rows; i++) {
                for (let j = 0; j < cols; j++) {
                    const input = document.getElementById(`match_${i}_${j}`);
                    if (input) input.value = dataset.cost_matrix[i][j];
                }
            }
        }
    } catch (error) {
        displayError('Failed to load dataset: ' + error.message);
    }
}

/**
 * Visualize Graph Matching solution
 */
function visualizeGraphMatching(matching, params, container) {
    const { cost_matrix } = params;
    const rows = cost_matrix.length;
    const cols = cost_matrix[0].length;

    let html = '<h3 style="color: #ffffff; margin-bottom: 15px;">Matching Result</h3>';
    html += '<div style="background: #2d2d30; padding: 20px; border-radius: 4px; border: 1px solid #3e3e42;">';
    
    let totalCost = 0;
    matching.forEach(([i, j]) => {
        const cost = cost_matrix[i][j];
        totalCost += cost;
        html += `<div style="margin: 10px 0; padding: 12px; background: #1e1e1e; border-radius: 4px; border-left: 3px solid #007acc; color: #ffffff; font-size: 15px;">`;
        html += `<strong style="color: #ffffff;">L${i} ↔ R${j}</strong>: Weight = <strong style="color: #007acc;">${cost}</strong>`;
        html += `</div>`;
    });

    html += `<div style="margin-top: 20px; padding: 15px; background: #264f78; border-radius: 4px; font-weight: bold; color: #ffffff; border: 1px solid #007acc; font-size: 16px;">`;
    html += `Total Matching Weight: <span style="color: #007acc;">${totalCost}</span>`;
    html += `</div>`;
    html += '</div>';

    container.innerHTML = html;
}

/**
 * Run solver comparison
 */
async function runComparison() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';

    try {
        const problemType = document.getElementById('problemType').value;
        const useDataset = document.getElementById('useDataset').checked;

        let problemParams;
        let datasetName = null;

        if (useDataset) {
            datasetName = document.getElementById('datasetSelector').value;
            if (!datasetName) {
                throw new Error('Please select a dataset');
            }
        } else {
            // Get problem params from form
            if (problemType === 'knapsack') {
                const weights = parseNumberArray(document.getElementById('weights').value);
                const values = parseNumberArray(document.getElementById('values').value);
                const capacity = parseInt(document.getElementById('capacity').value);
                problemParams = { weights, values, capacity };
            } else if (problemType === 'tsp') {
                problemParams = { distance_matrix: getDistanceMatrix() };
            } else if (problemType === 'graph_matching') {
                problemParams = { cost_matrix: getMatchingMatrix(), maximize: true };
            }
        }

        const payload = {
            problem_type: problemType,
            dataset_name: datasetName || 'custom',
            solvers: ['greedy', 'dp', 'backtracking', 'branch_and_bound', 'divide_and_conquer']
        };

        if (!useDataset) {
            // For custom problems, we need to use solve endpoint multiple times
            const results = [];
            for (const solver of payload.solvers) {
                const solvePayload = {
                    problem_type: problemType,
                    solver: solver,
                    problem_params: problemParams
                };
                
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(solvePayload)
                });

                if (response.ok) {
                    const result = await response.json();
                    results.push({
                        solver: solver,
                        value: result.value,
                        time_elapsed: result.info.time_elapsed,
                        nodes_explored: result.info.nodes_explored
                    });
                }
            }

            // Calculate analysis for custom problems
            const customAnalysis = calculateAnalysis(results, problemType);
            displayComparisonResults(results, problemType, customAnalysis);
        } else {
            // Use benchmark comparison endpoint
            const response = await fetch(`${API_BASE}/benchmark/compare`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error('Comparison failed');
            }

            const data = await response.json();
            displayComparisonResults(data.results, problemType, data.analysis);
        }

    } catch (error) {
        displayError(error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

/**
 * Calculate analysis and rankings for solver comparison
 */
function calculateAnalysis(results, problemType) {
    if (!results || results.length === 0) return null;

    const successfulResults = results.filter(r => r.value !== undefined);
    
    // Find best value
    let bestValue;
    if (problemType === 'knapsack' || problemType === 'graph_matching') {
        // Maximization
        bestValue = Math.max(...successfulResults.map(r => r.value));
    } else {
        // Minimization (TSP)
        bestValue = Math.min(...successfulResults.map(r => r.value > 0 ? r.value : Infinity));
    }

    // Find fastest
    const fastestTime = Math.min(...successfulResults.map(r => r.time_elapsed));
    const fastestSolver = successfulResults.find(r => r.time_elapsed === fastestTime)?.solver;

    // Find optimal solvers
    const optimalSolvers = successfulResults
        .filter(r => Math.abs(r.value - bestValue) < 0.01)
        .map(r => r.solver);

    // Calculate rankings
    const totalTime = successfulResults.reduce((sum, r) => sum + r.time_elapsed, 0);
    
    const rankings = successfulResults.map(result => {
        // Quality score (normalized)
        let quality;
        if (problemType === 'knapsack' || problemType === 'graph_matching') {
            quality = bestValue > 0 ? result.value / bestValue : 0;
        } else {
            quality = result.value > 0 ? bestValue / result.value : 0;
        }

        // Speed score (normalized, inverted so faster = higher)
        const speed = totalTime > 0 ? 1 - (result.time_elapsed / totalTime) : 0;

        // Overall score (60% quality, 40% speed)
        const overallScore = 0.6 * quality + 0.4 * speed;

        return {
            solver: result.solver,
            value: result.value,
            time: result.time_elapsed,
            quality_score: Math.round(quality * 100),
            speed_score: Math.round(speed * 100),
            overall_score: Math.round(overallScore * 100)
        };
    });

    // Sort by overall score
    rankings.sort((a, b) => b.overall_score - a.overall_score);

    return {
        best_value: bestValue,
        fastest_time: fastestTime,
        fastest_solver: fastestSolver,
        optimal_solvers: optimalSolvers,
        solver_rankings: rankings
    };
}

/**
 * Display comparison results
 */
function displayComparisonResults(results, problemType, analysis) {
    const resultsDiv = document.getElementById('results');
    const solutionInfo = document.getElementById('solutionInfo');
    const visualization = document.getElementById('visualization');

    resultsDiv.style.display = 'block';

    let html = '<h3 style="color: #ffffff; margin-bottom: 20px;">Solver Comparison</h3>';
    html += '<table style="width:100%; border-collapse: collapse; background: #2d2d30; border: 1px solid #3e3e42; border-radius: 4px;">';
    html += '<thead><tr style="background: #007acc;">';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Solver</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Value</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Time (s)</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Nodes</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Quality Score</th>';
    html += '</tr></thead><tbody>';

    // Use rankings if available, otherwise calculate simple scores
    if (analysis && analysis.solver_rankings) {
        analysis.solver_rankings.forEach(rank => {
            html += '<tr style="border-bottom: 1px solid #3e3e42;">';
            html += `<td style="padding: 12px; color: #ffffff; font-weight: 600;">${rank.solver}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${rank.value.toFixed(2)}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${rank.time.toFixed(4)}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${results.find(r => r.solver === rank.solver)?.nodes_explored || 0}</td>`;
            html += `<td style="padding: 12px; color: #007acc; font-weight: 700;">${rank.quality_score}%</td>`;
            html += '</tr>';
        });
    } else {
        // Fallback: display without scores if rankings not available
        results.forEach(r => {
            html += '<tr style="border-bottom: 1px solid #3e3e42;">';
            html += `<td style="padding: 12px; color: #ffffff; font-weight: 600;">${r.solver}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${r.value.toFixed(2)}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${r.time_elapsed.toFixed(4)}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${r.nodes_explored || 0}</td>`;
            html += `<td style="padding: 12px; color: #cccccc;">-</td>`;
            html += '</tr>';
        });
    }

    html += '</tbody></table>';

    if (analysis) {
        html += '<div style="margin-top: 20px; padding: 20px; background: #2d2d30; border-radius: 4px; border: 1px solid #007acc; color: #ffffff;">';
        html += `<strong style="color: #ffffff;">Best Value:</strong> <span style="color: #007acc; font-weight: bold;">${analysis.best_value}</span><br>`;
        html += `<strong style="color: #ffffff;">Fastest:</strong> <span style="color: #007acc;">${analysis.fastest_solver}</span> <span style="color: #cccccc;">(${analysis.fastest_time.toFixed(4)}s)</span><br>`;
        html += `<strong style="color: #ffffff;">Optimal Solvers:</strong> <span style="color: #007acc;">${analysis.optimal_solvers.join(', ')}</span>`;
        html += '</div>';
    }

    solutionInfo.innerHTML = html;
    visualization.innerHTML = '';
}

/**
 * Run batch benchmark
 */
async function runBatchBenchmark() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';

    try {
        const problemType = document.getElementById('problemType').value;

        const payload = {
            problem_type: problemType
        };

        const response = await fetch(`${API_BASE}/benchmark/batch`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error('Batch benchmark failed');
        }

        const data = await response.json();
        displayBatchResults(data);

    } catch (error) {
        displayError(error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

/**
 * Display batch benchmark results
 */
function displayBatchResults(data) {
    const resultsDiv = document.getElementById('results');
    const solutionInfo = document.getElementById('solutionInfo');
    const visualization = document.getElementById('visualization');

    resultsDiv.style.display = 'block';

    let html = '<h3 style="color: #ffffff; margin-bottom: 15px;">Batch Benchmark Results</h3>';
    html += `<p style="color: #cccccc; margin-bottom: 20px;">Tested ${data.datasets_tested} datasets with ${data.solvers_tested.length} solvers</p>`;

    html += '<h4 style="color: #ffffff; margin-bottom: 15px;">Aggregate Statistics</h4>';
    html += '<table style="width:100%; border-collapse: collapse; background: #2d2d30; margin-bottom: 20px; border: 1px solid #3e3e42; border-radius: 4px;">';
    html += '<thead><tr style="background: #007acc;">';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Solver</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Avg Time</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Success Rate</th>';
    html += '<th style="padding: 15px; color: #ffffff; text-align: left;">Avg Nodes</th>';
    html += '</tr></thead><tbody>';

    Object.entries(data.aggregate_statistics).forEach(([solver, stats]) => {
        if (typeof stats === 'object' && stats.avg_time !== undefined) {
            html += '<tr style="border-bottom: 1px solid #3e3e42;">';
            html += `<td style="padding: 12px; color: #ffffff; font-weight: 600;">${solver}</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${stats.avg_time} s</td>`;
            html += `<td style="padding: 12px; color: #007acc; font-weight: 600;">${stats.success_rate}%</td>`;
            html += `<td style="padding: 12px; color: #ffffff;">${stats.avg_nodes}</td>`;
            html += '</tr>';
        }
    });

    html += '</tbody></table>';

    if (data.aggregate_statistics.overall_fastest) {
        html += '<div style="padding: 20px; background: #264f78; border-radius: 4px; margin-top: 15px; border: 1px solid #007acc; color: #ffffff;">';
        html += `<strong style="color: #ffffff;">Overall Fastest:</strong> <span style="color: #007acc; font-weight: bold;">${data.aggregate_statistics.overall_fastest}</span><br>`;
        html += `<strong style="color: #ffffff;">Most Reliable:</strong> <span style="color: #007acc; font-weight: bold;">${data.aggregate_statistics.most_reliable}</span>`;
        html += '</div>';
    }

    solutionInfo.innerHTML = html;
    visualization.innerHTML = '';
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    generateCityInputs();
    generateMatchingMatrix();
});



document.getElementById('churnForm').addEventListener('submit', async function(event) {
    event.preventDefault();

    const formData = new FormData(this);
    const data = {};

    formData.forEach((value, key) => {
        data[key] = isNaN(value) ? value : parseFloat(value);
    });

    const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });

    const result = await response.json();
    displayResults(result);
});

function displayResults(result) {
    const resultsDiv = document.getElementById('results');

    // ✅ Display Churn Probability and Strategies
    let output = `
        <h3>Churn Probability: ${result.churn_probability}%</h3>
        <h4>Top Factors Influencing Churn:</h4>
        <ul>`;

    // ✅ Display Top 10 SHAP Features
    for (const [feature, value] of Object.entries(result.top_factors)) {
        output += `<li>${feature}: ${value.toFixed(4)}</li>`;
    }

    output += `</ul>`;

    // ✅ Retention Strategies
    if (result.retention_strategies.length > 0) {
        output += `<h4>Retention Strategies:</h4><ul>`;
        result.retention_strategies.forEach(strategy => {
            output += `<li>${strategy}</li>`;
        });
        output += `</ul>`;
    }

    resultsDiv.innerHTML = output;
}



/*
document.getElementById('churnForm').addEventListener('submit', async function(event) {
    event.preventDefault();

    const formData = new FormData(this);
    const data = {};

    formData.forEach((value, key) => {
        data[key] = isNaN(value) ? value : parseFloat(value);
    });

    const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });

    const result = await response.json();
    displayResults(result);
    fetchChartData();  // Reload chart data
});

function displayResults(result) {
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = `
        <h3>Churn Probability: ${result.churn_probability}%</h3>
        <p>Retention Strategies: ${result.retention_strategies.join(', ')}</p>
    `;
}

*/
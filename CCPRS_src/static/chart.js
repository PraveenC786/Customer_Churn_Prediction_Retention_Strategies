// Fetch and visualize churn data
async function fetchChartData() {
    const response = await fetch('/chart-data');
    const data = await response.json();

    const ctx = document.getElementById('churnChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: 'Churn Probability (%)',
                    data: data.churn_probabilities,
                    backgroundColor: 'rgba(255, 99, 132, 0.6)',
                    borderColor: 'rgba(255, 99, 132, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Retention Strategies Applied',
                    data: data.strategies,
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1
                }
            ]
        },
        options: {
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Load chart data after the DOM is ready
document.addEventListener('DOMContentLoaded', fetchChartData);
function initVisitorChart(mobileCount, desktopCount) {
    const ctx = document.getElementById('visitorChart').getContext('2d');

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['ሞባይል', 'ዴስክቶፕ'],
            datasets: [{
                data: [mobileCount, desktopCount],
                backgroundColor: ['#00ff00', '#222'],
                borderColor: '#333',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: 'white', font: { size: 14 } }
                }
            }
        }
    });
}
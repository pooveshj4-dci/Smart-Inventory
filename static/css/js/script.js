
const chartElement = document.getElementById("inventoryChart");

if (chartElement) {
    new Chart(chartElement, {
        type: "bar",

        data: {
            labels: [
                "Electronics",
                "Furniture",
                "Clothing",
                "Accessories"
            ],

            datasets: [{
                label: "Products",
                data: [12, 19, 8, 15],
                backgroundColor: "#3b82f6",
                borderRadius: 6
            }]
        },

        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true
                }
            }
        }
    });
}

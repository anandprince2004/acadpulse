"use strict";

let priorityChart = null;
let averagesChart = null;
let concernsChart = null;

const theme = getComputedStyle(document.documentElement);

const colors = {
    primary: theme.getPropertyValue("--primary").trim(),
    low: theme.getPropertyValue("--priority-low").trim(),
    moderate: theme.getPropertyValue("--priority-moderate").trim(),
    high: theme.getPropertyValue("--priority-high").trim()
};

function updateSummaryCards(data) {

    document.getElementById("total-students").textContent =
        data.total_students;

    document.getElementById("low-priority").textContent =
        data.priority_counts.Low;

    document.getElementById("moderate-priority").textContent =
        data.priority_counts.Moderate;

    document.getElementById("high-priority").textContent =
        data.priority_counts.High;
}

function destroyCharts() {

    priorityChart?.destroy();
    averagesChart?.destroy();
    concernsChart?.destroy();

    priorityChart = null;
    averagesChart = null;
    concernsChart = null;
}

function renderPriorityChart(counts) {

    priorityChart = new Chart(
        document.getElementById("priority-chart"),
        {
            type: "doughnut",

            data: {
                labels: ["Low", "Moderate", "High"],

                datasets: [{
                    data: [
                        counts.Low,
                        counts.Moderate,
                        counts.High
                    ],

                    backgroundColor: [
                        colors.low,
                        colors.moderate,
                        colors.high
                    ],

                    borderWidth: 2,
                    borderColor: "#FFFFFF"
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "65%",

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        }
    );
}

function renderAveragesChart(averages) {

    const labels = [
        "Attendance",
        "Examination",
        "Assignments"
    ];

    const values = [
        averages.attendance_percentage,
        averages.examination_marks,
        averages.assignment_completion
    ];

    document.getElementById("averages-summary").textContent =
        labels.map((label, index) =>
            `${label}: ${AcadPulse.formatPercentage(values[index])}`
        ).join(" | ");

    averagesChart = new Chart(
        document.getElementById("averages-chart"),
        {
            type: "bar",

            data: {
                labels: labels,

                datasets: [{
                    label: "Average Percentage",
                    data: values,
                    backgroundColor: colors.primary,
                    borderRadius: 6
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,

                        ticks: {
                            callback: value => `${value}%`
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    },

                    tooltip: {
                        callbacks: {
                            label: context =>
                                AcadPulse.formatPercentage(
                                    context.raw
                                )
                        }
                    }
                }
            }
        }
    );
}

function renderConcernsChart(concerns, totalStudents) {

    const labels = [
        "Attendance",
        "Examination",
        "Assignments"
    ];

    const values = [
        concerns.attendance,
        concerns.examination,
        concerns.assignment
    ];

    document.getElementById("concerns-summary").textContent =
        labels.map((label, index) =>
            `${label}: ${values[index]} students`
        ).join(" | ");

    concernsChart = new Chart(
        document.getElementById("concerns-chart"),
        {
            type: "bar",

            data: {
                labels: labels,

                datasets: [{
                    label: "Students with Concerns",
                    data: values,
                    backgroundColor: colors.primary,
                    borderRadius: 6
                }]
            },

            options: {
                indexAxis: "y",
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    x: {
                        beginAtZero: true,
                        max: totalStudents,

                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        }
    );
}

async function loadDashboard() {

    const loading = document.getElementById("dashboard-loading");
    const errorBox = document.getElementById("dashboard-error");
    const content = document.getElementById("dashboard-content");
    const emptyState = document.getElementById("dashboard-empty");
    const charts = document.getElementById("dashboard-charts");
    const refreshButton = document.getElementById("refresh-dashboard");

    refreshButton.disabled = true;

    loading.classList.remove("d-none");
    errorBox.classList.add("d-none");
    content.classList.add("d-none");

    destroyCharts();

    try {

        const data = await AcadPulse.apiRequest("/api/dashboard");

        updateSummaryCards(data);

        content.classList.remove("d-none");

        if (data.total_students === 0) {

            emptyState.classList.remove("d-none");
            charts.classList.add("d-none");

        } else {

            emptyState.classList.add("d-none");
            charts.classList.remove("d-none");

            renderPriorityChart(data.priority_counts);
            renderAveragesChart(data.averages);

            renderConcernsChart(
                data.indicator_concerns,
                data.total_students
            );
        }

    } catch (error) {

        destroyCharts();
        content.classList.add("d-none");

        errorBox.textContent =
            `Unable to load dashboard: ${error.message}`;

        errorBox.classList.remove("d-none");

    } finally {

        loading.classList.add("d-none");
        refreshButton.disabled = false;
    }
}

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("refresh-dashboard")
        .addEventListener("click", loadDashboard);

    loadDashboard();
});

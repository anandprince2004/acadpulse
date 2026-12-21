"use strict";

function setText(id, value) {

    document.getElementById(id).textContent = value;
}

function renderIndicatorStatus(id, score) {

    const badge = document.getElementById(id);

    const statuses = {

        0: {
            label: "Meets Preferred Threshold",
            className: "text-bg-success"
        },

        1: {
            label: "Moderate Concern",
            className: "text-bg-warning"
        },

        2: {
            label: "Severe Concern",
            className: "text-bg-danger"
        }

    };

    const status = statuses[score] ?? {
        label: "Unknown",
        className: "text-bg-secondary"
    };

    badge.className = `badge ${status.className}`;
    badge.textContent = status.label;
}

function renderList(id, items) {

    const list = document.getElementById(id);

    list.replaceChildren();

    items.forEach(item => {

        const listItem = document.createElement("li");

        listItem.className = "list-group-item px-0 py-3";

        listItem.textContent = item;

        list.appendChild(listItem);

    });
}

function renderStudentDetails(student) {

    setText("detail-student-id", student.student_id);

    setText("detail-score", `${student.support_score}/6`);

    setText("detail-concerns", `${student.concern_count}/3`);

    const priorityBadge = document.getElementById("detail-priority");

    priorityBadge.className =
        `badge fs-6 ${AcadPulse.priorityClass(student.support_priority)}`;

    priorityBadge.textContent =
        AcadPulse.priorityLabel(student.support_priority);

    setText(
        "detail-attendance",
        AcadPulse.formatPercentage(student.attendance_percentage, 2)
    );

    setText(
        "detail-marks",
        AcadPulse.formatPercentage(student.examination_marks, 2)
    );

    setText(
        "detail-assignments",
        AcadPulse.formatPercentage(student.assignment_completion, 2)
    );

    renderIndicatorStatus(
        "attendance-status",
        student.indicator_scores.attendance
    );

    renderIndicatorStatus(
        "examination-status",
        student.indicator_scores.examination
    );

    renderIndicatorStatus(
        "assignment-status",
        student.indicator_scores.assignment
    );

    setText(
        "classification-reason",
        student.classification_reason
    );

    renderList("indicator-reasons", student.reasons);

    renderList(
        "support-recommendations",
        student.recommendations
    );
}

async function loadStudentDetails() {

    const loading = document.getElementById("details-loading");
    const errorBox = document.getElementById("details-error");
    const content = document.getElementById("details-content");

    const studentId = content.dataset.studentId;

    loading.classList.remove("d-none");
    errorBox.classList.add("d-none");
    content.classList.add("d-none");

    try {

        const student = await AcadPulse.apiRequest(
            `/api/students/${encodeURIComponent(studentId)}`
        );

        renderStudentDetails(student);

        content.classList.remove("d-none");

        loadMentoringRecords();

    } catch (error) {

        errorBox.textContent = error.message;

        errorBox.classList.remove("d-none");

    } finally {

        loading.classList.add("d-none");
    }
}

document.addEventListener(
    "DOMContentLoaded",
    loadStudentDetails
);

"use strict";

let baselineStudent = null;
let simulationBusy = false;

function setSimulationText(id, value) {

    document.getElementById(id).textContent = value;
}

function getSimulationStudentId() {

    return document.getElementById("simulation-student-id")
        .value.trim().toUpperCase();
}

function setSimulationBusy(busy) {

    simulationBusy = busy;

    document.getElementById("simulation-fields").disabled = busy;
}

function clearSimulationResults() {

    document.getElementById("simulation-results")
        .classList.add("d-none");

    document.getElementById("simulation-empty")
        .classList.remove("d-none");
}

function showSimulationError(message = "") {

    const errorBox = document.getElementById("simulation-error");

    errorBox.textContent = message;

    errorBox.classList.toggle("d-none", !message);
}

function renderSimulationPriority(id, priority, large = false) {

    const badge = document.getElementById(id);

    badge.className =
        `badge ${large ? "fs-6 " : ""}${AcadPulse.priorityClass(priority)}`;

    badge.textContent = AcadPulse.priorityLabel(priority);
}

function renderSimulationList(id, items) {

    const list = document.getElementById(id);

    list.replaceChildren();

    items.forEach(item => {

        const element = document.createElement("li");

        element.className = "list-group-item px-0 py-3";
        element.textContent = item;

        list.appendChild(element);

    });
}

async function loadExistingStudent() {

    if (simulationBusy) {
        return;
    }

    showSimulationError();
    clearSimulationResults();

    baselineStudent = null;

    setSimulationText("simulation-status", "");

    const studentId = getSimulationStudentId();

    if (!/^[A-Z0-9_-]{1,30}$/.test(studentId)) {

        showSimulationError("Enter a valid student ID.");

        return;
    }

    setSimulationBusy(true);

    setSimulationText("simulation-status", "Loading student record...");

    try {

        const student = await AcadPulse.apiRequest(
            `/api/students/${encodeURIComponent(studentId)}`
        );

        baselineStudent = student;

        document.getElementById("simulation-student-id").value =
            student.student_id;

        document.getElementById("simulation-attendance").value =
            student.attendance_percentage;

        document.getElementById("simulation-marks").value =
            student.examination_marks;

        document.getElementById("simulation-assignments").value =
            student.assignment_completion;

        setSimulationText(
            "simulation-status",
            `Student ${student.student_id} loaded. Modify the values to simulate a scenario.`
        );

    } catch (error) {

        showSimulationError(error.message);

        setSimulationText("simulation-status", "");

    } finally {

        setSimulationBusy(false);
    }
}

function renderSimulationResults(student) {

    renderSimulationPriority(
        "simulated-priority",
        student.support_priority,
        true
    );

    setSimulationText(
        "simulated-score",
        `${student.support_score}/6`
    );

    setSimulationText(
        "simulated-concerns",
        `${student.concern_count}/3`
    );

    setSimulationText(
        "simulated-reason",
        student.classification_reason
    );

    renderSimulationList(
        "simulated-reasons",
        student.reasons
    );

    renderSimulationList(
        "simulated-recommendations",
        student.recommendations
    );

    const comparison = document.getElementById(
        "simulation-comparison"
    );

    comparison.classList.add("d-none");

    if (
        baselineStudent &&
        baselineStudent.student_id === student.student_id
    ) {

        renderSimulationPriority(
            "original-priority",
            baselineStudent.support_priority
        );

        renderSimulationPriority(
            "comparison-priority",
            student.support_priority
        );

        setSimulationText(
            "original-score",
            `${baselineStudent.support_score}/6`
        );

        setSimulationText(
            "comparison-score",
            `${student.support_score}/6`
        );

        comparison.classList.remove("d-none");
    }

    document.getElementById("simulation-empty")
        .classList.add("d-none");

    document.getElementById("simulation-results")
        .classList.remove("d-none");
}

async function runSimulation(event) {

    event.preventDefault();

    if (simulationBusy) {
        return;
    }

    showSimulationError();
    clearSimulationResults();

    setSimulationText("simulation-status", "");

    const payload = {

        student_id: getSimulationStudentId(),

        attendance_percentage:
            document.getElementById("simulation-attendance")
                .valueAsNumber,

        examination_marks:
            document.getElementById("simulation-marks")
                .valueAsNumber,

        assignment_completion:
            document.getElementById("simulation-assignments")
                .valueAsNumber

    };

    if (!/^[A-Z0-9_-]{1,30}$/.test(payload.student_id)) {

        showSimulationError("Enter a valid student ID.");

        return;
    }

    const values = [
        payload.attendance_percentage,
        payload.examination_marks,
        payload.assignment_completion
    ];

    if (values.some(value =>
        !Number.isFinite(value) || value < 0 || value > 100
    )) {

        showSimulationError(
            "Academic indicators must be between 0 and 100."
        );

        return;
    }

    setSimulationBusy(true);

    setSimulationText("simulation-status", "Running simulation...");

    try {

        const result = await AcadPulse.apiRequest(
            "/api/analyze",
            {
                method: "POST",
                body: payload
            }
        );

        renderSimulationResults(result);

        setSimulationText(
            "simulation-status",
            "Simulation completed. No student records were modified."
        );

    } catch (error) {

        showSimulationError(error.message);

        setSimulationText("simulation-status", "");

    } finally {

        setSimulationBusy(false);
    }
}

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("simulation-form");

    document.getElementById("load-existing-student")
        .addEventListener("click", loadExistingStudent);

    form.addEventListener("submit", runSimulation);

    form.addEventListener("input", event => {

        clearSimulationResults();
        showSimulationError();

        setSimulationText("simulation-status", "");

        if (event.target.id === "simulation-student-id") {
            baselineStudent = null;
        }

    });

    form.addEventListener("reset", () => {

        baselineStudent = null;

        clearSimulationResults();
        showSimulationError();

        setSimulationText("simulation-status", "");

    });

});

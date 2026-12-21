"use strict";

let students = [];

function createCell(value) {

    const cell = document.createElement("td");
    cell.textContent = value;

    return cell;
}

function renderStudents() {

    const tableBody = document.getElementById("students-table-body");
    const count = document.getElementById("students-count");

    const search = document.getElementById("student-search")
        .value.trim().toUpperCase();

    const priority = document.getElementById("priority-filter").value;

    const filteredStudents = students.filter(student => {

        const matchesSearch =
            student.student_id.toUpperCase().includes(search);

        const matchesPriority =
            priority === "All" ||
            student.support_priority === priority;

        return matchesSearch && matchesPriority;
    });

    tableBody.replaceChildren();

    count.textContent =
        `Showing ${filteredStudents.length} of ${students.length} students`;

    if (filteredStudents.length === 0) {

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 6;
        cell.className = "text-center text-secondary py-5";

        cell.textContent = students.length === 0
            ? "No student records available."
            : "No students match your search or filter.";

        row.appendChild(cell);
        tableBody.appendChild(row);

        return;
    }

    filteredStudents.forEach(student => {

        const row = document.createElement("tr");

        const idCell = createCell(student.student_id);
        idCell.classList.add("fw-semibold");

        row.appendChild(idCell);

        row.appendChild(
            createCell(
                AcadPulse.formatPercentage(
                    student.attendance_percentage, 2
                )
            )
        );

        row.appendChild(
            createCell(
                AcadPulse.formatPercentage(
                    student.examination_marks, 2
                )
            )
        );

        row.appendChild(
            createCell(
                AcadPulse.formatPercentage(
                    student.assignment_completion, 2
                )
            )
        );

        row.appendChild(
            createCell(`${student.support_score}/6`)
        );

        const priorityCell = document.createElement("td");
        const badge = document.createElement("span");

        badge.className =
            `badge ${AcadPulse.priorityClass(student.support_priority)}`;

        badge.textContent =
            AcadPulse.priorityLabel(student.support_priority);

        priorityCell.appendChild(badge);
        row.appendChild(priorityCell);

        tableBody.appendChild(row);
    });
}

async function loadStudents() {

    const loading = document.getElementById("students-loading");
    const errorBox = document.getElementById("students-error");
    const content = document.getElementById("students-content");
    const refreshButton = document.getElementById("refresh-students");

    loading.classList.remove("d-none");
    errorBox.classList.add("d-none");
    content.classList.add("d-none");

    refreshButton.disabled = true;

    try {

        const data = await AcadPulse.apiRequest("/api/students");

        students = data.students;

        renderStudents();

        content.classList.remove("d-none");

    } catch (error) {

        errorBox.textContent =
            `Unable to load student records: ${error.message}`;

        errorBox.classList.remove("d-none");

    } finally {

        loading.classList.add("d-none");
        refreshButton.disabled = false;
    }
}

let addingStudent = false;

async function addStudent(event) {

    event.preventDefault();

    const form = document.getElementById("add-student-form");
    const errorBox = document.getElementById("add-student-error");
    const successBox = document.getElementById("students-success");
    const saveButton = document.getElementById("save-student");

    const modal = bootstrap.Modal.getOrCreateInstance(
        document.getElementById("add-student-modal")
    );

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");

    const payload = {

        student_id: document.getElementById("new-student-id")
            .value.trim().toUpperCase(),

        attendance_percentage:
            document.getElementById("new-attendance").valueAsNumber,

        examination_marks:
            document.getElementById("new-marks").valueAsNumber,

        assignment_completion:
            document.getElementById("new-assignments").valueAsNumber

    };

    if (!/^[A-Z0-9_-]{1,30}$/.test(payload.student_id)) {

        errorBox.textContent = "Invalid student ID.";
        errorBox.classList.remove("d-none");

        return;
    }

    const indicators = [
        payload.attendance_percentage,
        payload.examination_marks,
        payload.assignment_completion
    ];

    if (indicators.some(value =>
        !Number.isFinite(value) || value < 0 || value > 100
    )) {

        errorBox.textContent =
            "All academic indicators must be between 0 and 100.";

        errorBox.classList.remove("d-none");

        return;
    }

    addingStudent = true;
    saveButton.disabled = true;
    saveButton.textContent = "Saving...";

    try {

        const student = await AcadPulse.apiRequest("/api/students", {
            method: "POST",
            body: payload
        });

        addingStudent = false;

        modal.hide();
        form.reset();

        document.getElementById("student-search").value = "";
        document.getElementById("priority-filter").value = "All";

        successBox.textContent =
            `Student ${student.student_id} added successfully.`;

        successBox.classList.remove("d-none");

        await loadStudents();

    } catch (error) {

        errorBox.textContent = error.message;
        errorBox.classList.remove("d-none");

    } finally {

        addingStudent = false;
        saveButton.disabled = false;
        saveButton.textContent = "Save Student";

    }
}

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("student-search")
        .addEventListener("input", renderStudents);

    document.getElementById("priority-filter")
        .addEventListener("change", renderStudents);

    document.getElementById("refresh-students")
        .addEventListener("click", loadStudents);

    document.getElementById("add-student-form")
        .addEventListener("submit", addStudent);

    const modal = document.getElementById("add-student-modal");

    modal.addEventListener("hide.bs.modal", event => {

        if (addingStudent) {
            event.preventDefault();
        }

    });

    modal.addEventListener("hidden.bs.modal", () => {

        document.getElementById("add-student-form").reset();

        document.getElementById("add-student-error")
            .classList.add("d-none");

    });

    loadStudents();
});

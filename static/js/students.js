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

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("student-search")
        .addEventListener("input", renderStudents);

    document.getElementById("priority-filter")
        .addEventListener("change", renderStudents);

    document.getElementById("refresh-students")
        .addEventListener("click", loadStudents);

    loadStudents();
});

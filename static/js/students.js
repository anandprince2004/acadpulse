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

        cell.colSpan = 7;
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

        const actionsCell = document.createElement("td");

        const actions = document.createElement("div");
        actions.className = "d-flex gap-2";
        
        const viewButton = document.createElement("a");

        viewButton.className = "btn btn-sm btn-outline-primary";
        viewButton.textContent = "View";

        viewButton.href =
            `/students/${encodeURIComponent(student.student_id)}`;

        const editButton = document.createElement("button");

        editButton.type = "button";
        editButton.className = "btn btn-sm btn-outline-primary";
        editButton.textContent = "Edit";

        editButton.addEventListener("click", () => {
            openEditStudent(student);
        });

        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.className = "btn btn-sm btn-outline-danger";
        deleteButton.textContent = "Delete";

        deleteButton.addEventListener("click", () => {
            deleteStudent(student.student_id, deleteButton);
        });

        actions.append(viewButton, editButton, deleteButton);
        actionsCell.appendChild(actions);
        row.appendChild(actionsCell);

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
let editingStudentId = null;
let deletingStudent = false;

function openEditStudent(student) {

    editingStudentId = student.student_id;

    document.getElementById("add-student-title").textContent =
        "Edit Student";

    const idInput = document.getElementById("new-student-id");

    idInput.value = student.student_id;
    idInput.readOnly = true;

    document.getElementById("new-attendance").value =
        student.attendance_percentage;

    document.getElementById("new-marks").value =
        student.examination_marks;

    document.getElementById("new-assignments").value =
        student.assignment_completion;

    document.getElementById("save-student").textContent =
        "Update Student";

    document.getElementById("add-student-error")
        .classList.add("d-none");

    const modal = bootstrap.Modal.getOrCreateInstance(
        document.getElementById("add-student-modal")
    );

    modal.show();
}

function resetStudentForm() {

    editingStudentId = null;

    document.getElementById("add-student-form").reset();

    document.getElementById("new-student-id").readOnly = false;

    document.getElementById("add-student-title").textContent =
        "Add Student";

    document.getElementById("save-student").textContent =
        "Save Student";

    document.getElementById("add-student-error")
        .classList.add("d-none");
}

async function saveStudent(event) {

    event.preventDefault();

    if (addingStudent) {
        return;
    }

    const errorBox = document.getElementById("add-student-error");
    const successBox = document.getElementById("students-success");
    const saveButton = document.getElementById("save-student");

    const modal = bootstrap.Modal.getOrCreateInstance(
        document.getElementById("add-student-modal")
    );

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");

    const isEditing = editingStudentId !== null;

    const studentId = isEditing
        ? editingStudentId
        : document.getElementById("new-student-id")
            .value.trim().toUpperCase();

    const payload = {

        attendance_percentage:
            document.getElementById("new-attendance").valueAsNumber,

        examination_marks:
            document.getElementById("new-marks").valueAsNumber,

        assignment_completion:
            document.getElementById("new-assignments").valueAsNumber

    };

    if (!/^[A-Z0-9_-]{1,30}$/.test(studentId)) {

        errorBox.textContent = "Invalid student ID.";
        errorBox.classList.remove("d-none");

        return;
    }

    const indicators = Object.values(payload);

    if (indicators.some(value =>
        !Number.isFinite(value) || value < 0 || value > 100
    )) {

        errorBox.textContent =
            "All academic indicators must be between 0 and 100.";

        errorBox.classList.remove("d-none");

        return;
    }

    if (!isEditing) {
        payload.student_id = studentId;
    }

    const endpoint = isEditing
        ? `/api/students/${encodeURIComponent(studentId)}`
        : "/api/students";

    addingStudent = true;
    saveButton.disabled = true;
    saveButton.textContent = "Saving...";

    try {

        const student = await AcadPulse.apiRequest(endpoint, {

            method: isEditing ? "PUT" : "POST",
            body: payload

        });

        addingStudent = false;

        modal.hide();

        document.getElementById("student-search").value = "";
        document.getElementById("priority-filter").value = "All";

        successBox.textContent = isEditing

            ? `Student ${student.student_id} updated successfully.`

            : `Student ${student.student_id} added successfully.`;

        successBox.classList.remove("d-none");

        await loadStudents();

    } catch (error) {

        errorBox.textContent = error.message;
        errorBox.classList.remove("d-none");

    } finally {

        addingStudent = false;
        saveButton.disabled = false;

        saveButton.textContent = editingStudentId !== null
            ? "Update Student"
            : "Save Student";

    }
}

async function deleteStudent(studentId, button) {

    if (deletingStudent) {
        return;
    }

    const confirmed = window.confirm(

        `Are you sure you want to delete student ${studentId}?\n\n` +

        "All associated mentoring records will also be permanently deleted.\n\n" +

        "This action cannot be undone."

    );

    if (!confirmed) {
        return;
    }

    const errorBox = document.getElementById("students-error");
    const successBox = document.getElementById("students-success");

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");

    deletingStudent = true;
    button.disabled = true;
    button.textContent = "Deleting...";

    try {

        await AcadPulse.apiRequest(
            `/api/students/${encodeURIComponent(studentId)}`,
            {
                method: "DELETE"
            }
        );

        successBox.textContent =
            `Student ${studentId} deleted successfully.`;

        successBox.classList.remove("d-none");

        await loadStudents();

    } catch (error) {

        errorBox.textContent =
            `Unable to delete student: ${error.message}`;

        errorBox.classList.remove("d-none");

    } finally {

        deletingStudent = false;
        button.disabled = false;
        button.textContent = "Delete";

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
        .addEventListener("submit", saveStudent);

    const modal = document.getElementById("add-student-modal");

    modal.addEventListener("hide.bs.modal", event => {

        if (addingStudent) {
            event.preventDefault();
        }

    });

    modal.addEventListener("hidden.bs.modal", resetStudentForm);

    loadStudents();
});

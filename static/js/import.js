"use strict";

const MAX_FILE_SIZE = 2 * 1024 * 1024;

let importingStudents = false;

function renderValidationErrors(errors) {

    const section = document.getElementById("validation-section");
    const tableBody = document.getElementById("validation-errors");

    tableBody.replaceChildren();

    section.classList.add("d-none");

    if (!Array.isArray(errors) || errors.length === 0) {
        return;
    }

    errors.forEach(error => {

        const row = document.createElement("tr");

        const values = [
            error.row ?? "—",
            error.field ?? "—",
            error.message ?? "Validation failed."
        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value;

            row.appendChild(cell);

        });

        tableBody.appendChild(row);

    });

    section.classList.remove("d-none");
}

async function importStudents(event) {

    event.preventDefault();

    if (importingStudents) {
        return;
    }

    const form = document.getElementById("import-form");
    const fileInput = document.getElementById("csv-file");
    const button = document.getElementById("import-button");

    const successBox = document.getElementById("import-success");
    const errorBox = document.getElementById("import-error");

    successBox.classList.add("d-none");
    errorBox.classList.add("d-none");

    renderValidationErrors([]);

    const file = fileInput.files[0];

    if (!file) {

        errorBox.textContent = "Please select a CSV file.";
        errorBox.classList.remove("d-none");

        return;
    }

    if (!file.name.toLowerCase().endsWith(".csv")) {

        errorBox.textContent = "Only CSV files are supported.";
        errorBox.classList.remove("d-none");

        return;
    }

    if (file.size > MAX_FILE_SIZE) {

        errorBox.textContent = "CSV file exceeds the 2 MB limit.";
        errorBox.classList.remove("d-none");

        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    importingStudents = true;

    button.disabled = true;
    fileInput.disabled = true;

    button.innerHTML = `
        <span class="spinner-border spinner-border-sm me-1"
              aria-hidden="true"></span>
        Importing...
    `;

    try {

        const result = await AcadPulse.apiRequest(
            "/api/students/upload",
            {
                method: "POST",
                body: formData
            }
        );

        successBox.textContent =
            `${result.message} Records imported: ${result.imported_count}.`;

        successBox.classList.remove("d-none");

        form.reset();

    } catch (error) {

        errorBox.textContent = error.message;

        errorBox.classList.remove("d-none");

        renderValidationErrors(error.detail?.errors);

    } finally {

        importingStudents = false;

        button.disabled = false;
        fileInput.disabled = false;

        button.innerHTML = `
            <i class="bi bi-upload me-1"></i>
            Import Students
        `;

    }
}

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("import-form")
        .addEventListener("submit", importStudents);

});

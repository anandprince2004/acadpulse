"use strict";

let editingMentoringId = null;
let mentoringBusy = false;

function formatMentoringTimestamp(timestamp) {

    if (!timestamp) {
        return "—";
    }

    const date = new Date(
        timestamp.replace(" ", "T") + "Z"
    );

    if (Number.isNaN(date.getTime())) {
        return "—";
    }

    const formattedDate = new Intl.DateTimeFormat("en-IN", {

        timeZone: "Asia/Kolkata",

        day: "2-digit",
        month: "short",
        year: "numeric",

        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",

        hour12: true

    }).format(date);

    return `${formattedDate} IST`;
}

function getMentoringEndpoint() {

    const studentId = document.getElementById("details-content")
        .dataset.studentId;

    return `/api/students/${encodeURIComponent(studentId)}/mentoring`;
}

function showMentoringMessage(id, message = "") {

    const box = document.getElementById(id);

    box.textContent = message;

    box.classList.toggle("d-none", !message);
}

function setMentoringBusy(busy) {

    mentoringBusy = busy;

    document.getElementById("mentoring-fields").disabled = busy;

    document.getElementById("refresh-mentoring").disabled = busy;

    document.querySelectorAll("#mentoring-list button")
        .forEach(button => {
            button.disabled = busy;
        });
}

async function runMentoringTask(task) {

    if (mentoringBusy) {
        return;
    }

    setMentoringBusy(true);

    showMentoringMessage("mentoring-error");
    showMentoringMessage("mentoring-success");

    try {

        await task();

    } catch (error) {

        showMentoringMessage("mentoring-error", error.message);

    } finally {

        setMentoringBusy(false);
    }
}

function mentoringStatusClass(status) {

    const classes = {

        "Planned": "text-bg-secondary",

        "In Progress": "text-bg-warning",

        "Completed": "text-bg-success"

    };

    return classes[status] ?? "text-bg-secondary";
}

function renderMentoringRecords(data) {

    const list = document.getElementById("mentoring-list");

    const count = document.getElementById("mentoring-count");

    list.replaceChildren();

    count.textContent = `Total mentoring records: ${data.total}`;

    if (data.records.length === 0) {

        const empty = document.createElement("div");

        empty.className =
            "border rounded-3 text-center text-secondary p-4";

        empty.textContent = "No mentoring records available.";

        list.appendChild(empty);

        return;
    }

    data.records.forEach(record => {

        const card = document.createElement("article");

        card.className = "border rounded-3 p-3";

        const header = document.createElement("div");

        header.className =
            "d-flex flex-wrap justify-content-between gap-2 mb-3";

        const action = document.createElement("h6");

        action.className = "mb-0 text-break";

        action.textContent = record.support_action;

        const badge = document.createElement("span");

        badge.className =
            `badge align-self-start ${mentoringStatusClass(record.status)}`;

        badge.textContent = record.status;

        header.append(action, badge);

        const notes = document.createElement("p");

        notes.className = "small text-secondary text-break";

        notes.style.whiteSpace = "pre-wrap";

        notes.textContent = record.notes || "No additional notes.";

        const timestamps = document.createElement("div");

        timestamps.className = "small text-secondary mb-3";

        const created = document.createElement("div");

        created.textContent = `Created: ${formatMentoringTimestamp(record.created_at)}`;

        const updated = document.createElement("div");

        updated.textContent = `Updated: ${formatMentoringTimestamp(record.updated_at)}`;

        timestamps.append(created, updated);

        const actions = document.createElement("div");

        actions.className = "d-flex gap-2";

        const editButton = document.createElement("button");

        editButton.type = "button";

        editButton.className = "btn btn-sm btn-outline-primary";

        editButton.textContent = "Edit";

        editButton.addEventListener("click", () => {

            editMentoringRecord(record);

        });

        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.className = "btn btn-sm btn-outline-danger";

        deleteButton.textContent = "Delete";

        deleteButton.addEventListener("click", () => {

            deleteMentoringRecord(record.mentoring_id);

        });

        actions.append(editButton, deleteButton);

        card.append(header, notes, timestamps, actions);

        list.appendChild(card);

    });
}

async function refreshMentoringList() {

    const count = document.getElementById("mentoring-count");

    const list = document.getElementById("mentoring-list");

    count.textContent = "Loading mentoring records...";

    list.replaceChildren();

    try {

        const data = await AcadPulse.apiRequest(
            getMentoringEndpoint()
        );

        renderMentoringRecords(data);

    } catch (error) {

        count.textContent = "Unable to load mentoring records.";

        throw error;
    }
}

async function loadMentoringRecords() {

    await runMentoringTask(refreshMentoringList);
}

function resetMentoringForm() {

    editingMentoringId = null;

    document.getElementById("mentoring-form").reset();

    document.getElementById("mentoring-form-title")
        .textContent = "Add Mentoring Record";

    document.getElementById("save-mentoring")
        .textContent = "Save Record";

    document.getElementById("cancel-mentoring")
        .classList.add("d-none");
}

function editMentoringRecord(record) {

    if (mentoringBusy) {
        return;
    }

    editingMentoringId = record.mentoring_id;

    showMentoringMessage("mentoring-error");
    showMentoringMessage("mentoring-success");

    document.getElementById("mentoring-action").value =
        record.support_action;

    document.getElementById("mentoring-notes").value =
        record.notes;

    document.getElementById("mentoring-status").value =
        record.status;

    document.getElementById("mentoring-form-title")
        .textContent = "Edit Mentoring Record";

    document.getElementById("save-mentoring")
        .textContent = "Update Record";

    document.getElementById("cancel-mentoring")
        .classList.remove("d-none");

    document.getElementById("mentoring-action").focus();
}

async function saveMentoringRecord(event) {

    event.preventDefault();

    if (mentoringBusy) {
        return;
    }

    const payload = {

        support_action:
            document.getElementById("mentoring-action")
                .value.trim(),

        notes:
            document.getElementById("mentoring-notes")
                .value.trim(),

        status:
            document.getElementById("mentoring-status").value

    };

    if (
        payload.support_action.length === 0 ||
        payload.support_action.length > 500
    ) {

        showMentoringMessage("mentoring-success");

        showMentoringMessage(
            "mentoring-error",
            "Support action must contain 1 to 500 characters."
        );

        return;
    }

    if (payload.notes.length > 2000) {

        showMentoringMessage("mentoring-success");

        showMentoringMessage(
            "mentoring-error",
            "Mentoring notes cannot exceed 2,000 characters."
        );

        return;
    }

    const isEditing = editingMentoringId !== null;

    const endpoint = isEditing
        ? `${getMentoringEndpoint()}/${editingMentoringId}`
        : getMentoringEndpoint();

    await runMentoringTask(async () => {

        await AcadPulse.apiRequest(endpoint, {

            method: isEditing ? "PUT" : "POST",

            body: payload

        });

        resetMentoringForm();

        showMentoringMessage(
            "mentoring-success",
            isEditing
                ? "Mentoring record updated successfully."
                : "Mentoring record added successfully."
        );

        await refreshMentoringList();

    });
}

async function deleteMentoringRecord(mentoringId) {

    if (mentoringBusy) {
        return;
    }

    const confirmed = window.confirm(
        "Are you sure you want to permanently delete " +
        "this mentoring record?"
    );

    if (!confirmed) {
        return;
    }

    await runMentoringTask(async () => {

        await AcadPulse.apiRequest(
            `${getMentoringEndpoint()}/${mentoringId}`,
            {
                method: "DELETE"
            }
        );

        if (editingMentoringId === mentoringId) {

            resetMentoringForm();

        }

        showMentoringMessage(
            "mentoring-success",
            "Mentoring record deleted successfully."
        );

        await refreshMentoringList();

    });
}

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("mentoring-form")
        .addEventListener("submit", saveMentoringRecord);

    document.getElementById("refresh-mentoring")
        .addEventListener("click", loadMentoringRecords);

    document.getElementById("cancel-mentoring")
        .addEventListener("click", resetMentoringForm);

});

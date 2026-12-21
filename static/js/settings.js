"use strict";

const indicators = {
    attendance: "Attendance",
    examination: "Examination Marks",
    assignment: "Assignment Completion"
};

let rulesBusy = false;

function populateRules(rules) {

    Object.keys(indicators).forEach(indicator => {

        document.getElementById(
            `${indicator}-preferred`
        ).value = rules[indicator].preferred_threshold;

        document.getElementById(
            `${indicator}-severe`
        ).value = rules[indicator].severe_threshold;

    });
}

function collectRules() {

    const rules = {};

    Object.entries(indicators).forEach(([indicator, label]) => {

        const preferred = document.getElementById(
            `${indicator}-preferred`
        ).valueAsNumber;

        const severe = document.getElementById(
            `${indicator}-severe`
        ).valueAsNumber;

        if (
            !Number.isFinite(preferred) ||
            !Number.isFinite(severe) ||
            preferred < 0 ||
            preferred > 100 ||
            severe < 0 ||
            severe > 100
        ) {

            throw new Error(
                `${label}: Thresholds must be between 0 and 100.`
            );
        }

        if (severe >= preferred) {

            throw new Error(
                `${label}: Severe threshold must be lower ` +
                "than the preferred threshold."
            );
        }

        rules[indicator] = {
            preferred_threshold: preferred,
            severe_threshold: severe
        };

    });

    return rules;
}

async function loadRules() {

    if (rulesBusy) {
        return;
    }

    const loading = document.getElementById("settings-loading");
    const content = document.getElementById("settings-content");
    const errorBox = document.getElementById("settings-error");
    const successBox = document.getElementById("settings-success");
    const fields = document.getElementById("settings-fields");
    const reloadButton = document.getElementById("reload-rules");

    rulesBusy = true;

    fields.disabled = true;
    reloadButton.disabled = true;

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");
    content.classList.add("d-none");

    loading.classList.remove("d-none");

    try {

        const rules = await AcadPulse.apiRequest("/api/rules");

        populateRules(rules);

        content.classList.remove("d-none");

        fields.disabled = false;

    } catch (error) {

        errorBox.textContent =
            `Unable to load settings: ${error.message}`;

        errorBox.classList.remove("d-none");

    } finally {

        rulesBusy = false;

        reloadButton.disabled = false;

        loading.classList.add("d-none");
    }
}

async function persistRules(rules, confirmation, successMessage) {

    if (rulesBusy) {
        return;
    }

    const fields = document.getElementById("settings-fields");
    const saveButton = document.getElementById("save-rules");
    const reloadButton = document.getElementById("reload-rules");
    const errorBox = document.getElementById("settings-error");
    const successBox = document.getElementById("settings-success");

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");

    if (!window.confirm(confirmation)) {
        return;
    }

    rulesBusy = true;

    fields.disabled = true;
    reloadButton.disabled = true;

    saveButton.textContent = "Saving...";

    try {

        const updatedRules = await AcadPulse.apiRequest(
            "/api/rules",
            {
                method: "PUT",
                body: rules
            }
        );

        populateRules(updatedRules);

        successBox.textContent = successMessage;

        successBox.classList.remove("d-none");

    } catch (error) {

        errorBox.textContent = error.message;

        errorBox.classList.remove("d-none");

    } finally {

        rulesBusy = false;

        fields.disabled = false;
        reloadButton.disabled = false;

        saveButton.innerHTML = `
            <i class="bi bi-check-lg me-1"></i>
            Save Settings
        `;
    }
}

async function saveRules(event) {

    event.preventDefault();

    if (rulesBusy) {
        return;
    }

    const errorBox = document.getElementById("settings-error");
    const successBox = document.getElementById("settings-success");

    errorBox.classList.add("d-none");
    successBox.classList.add("d-none");

    let rules;

    try {

        rules = collectRules();

    } catch (error) {

        errorBox.textContent = error.message;

        errorBox.classList.remove("d-none");

        return;
    }

    await persistRules(
        rules,
        "Updating classification thresholds will affect all " +
        "student support assessments. Continue?",
        "Classification settings updated successfully."
    );
}

async function resetRules() {

    if (rulesBusy) {
        return;
    }

    const form = document.getElementById("settings-form");

    const defaultRules = JSON.parse(form.dataset.defaultRules);

    await persistRules(
        defaultRules,
        "Reset all classification thresholds to their original defaults?",
        "Classification settings reset to default values successfully."
    );
}

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("settings-form")
        .addEventListener("submit", saveRules);

    document.getElementById("reload-rules")
        .addEventListener("click", loadRules);

    document.getElementById("reset-rules")
        .addEventListener("click", resetRules);

    loadRules();

});

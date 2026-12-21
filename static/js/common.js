"use strict";

const AcadPulse = {

    async apiRequest(endpoint, options = {}) {

        const headers = new Headers(options.headers);

        headers.set("Accept", "application/json");

        let body = options.body;

        if (body !== undefined &&
            body !== null &&
            !(body instanceof FormData)) {

            headers.set("Content-Type", "application/json");
            body = JSON.stringify(body);
        }

        const response = await fetch(endpoint, {
            ...options,
            headers,
            body
        });

        if (response.status === 204) {
            return null;
        }

        const contentType =
            response.headers.get("content-type") || "";

        const data = contentType.includes("application/json")
            ? await response.json()
            : await response.text();

        if (!response.ok) {

            const detail = data?.detail;

            const error = new Error(
                this.formatError(detail, response.status)
            );

            error.status = response.status;
            error.detail = detail;

            throw error;
        }

        return data;
    },

    formatError(detail, status = 500) {

        if (typeof detail === "string") {
            return detail;
        }

        if (Array.isArray(detail)) {
            return detail.map(error => {

                const field = (error.loc || [])
                    .slice(1)
                    .join(".");

                return field
                    ? `${field}: ${error.msg}`
                    : error.msg;

            }).join("\n");
        }

        if (detail && typeof detail.message === "string") {
            return detail.message;
        }

        return `Request failed (HTTP ${status}).`;
    },

    formatPercentage(value, decimals = 1) {

        if (typeof value !== "number" ||
            !Number.isFinite(value)) {
            return "—";
        }

        return `${value.toFixed(decimals)}%`;
    },

    priorityLabel(priority) {

        const labels = {
            Low: "Low Support Priority",
            Moderate: "Moderate Support Priority",
            High: "High Support Priority"
        };

        return Object.hasOwn(labels, priority)
            ? labels[priority]
            : "Unknown Priority";
    },

    priorityClass(priority) {

        const classes = {
            Low: "text-bg-success",
            Moderate: "text-bg-warning",
            High: "text-bg-danger"
        };

        return Object.hasOwn(classes, priority)
            ? classes[priority]
            : "text-bg-secondary";
    }

};


document.addEventListener("DOMContentLoaded", () => {

    const mobileMenuButton = document.getElementById("mobile-menu-button");
    const mobileMenu = document.getElementById("mobile-menu");

    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener("click", () => {
            mobileMenu.classList.toggle("hidden");
        });
    }

    const checklist = document.getElementById("action-checklist");

    if (!checklist) {
        return;
    }

    const submissionId = checklist.dataset.submissionId;

    if (!/^\d+$/.test(submissionId || "")) {
        return;
    }

    const actionUrl =
        `/api/submissions/${submissionId}/action-plan`;

    const feedbackUrl =
        `/api/submissions/${submissionId}/feedback`;

    const saveButton = document.getElementById("save-action-plan");
    const progress = document.getElementById("action-progress");
    const saveStatus = document.getElementById("action-save-status");

    const yesButton = document.getElementById("feedback-yes");
    const noButton = document.getElementById("feedback-no");
    const feedbackStatus = document.getElementById("feedback-status");

    const checkboxes = Array.from(
        checklist.querySelectorAll(
            ".action-checkbox[data-step-key]"
        )
    );

    function updateProgress() {
        const completed = checkboxes.filter(
            checkbox => checkbox.checked
        ).length;

        if (progress) {
            progress.textContent =
                `${completed} of ${checkboxes.length} steps completed`;
        }
    }

    async function apiRequest(url, method = "GET", payload = null) {
        const options = {
            method: method,
            cache: "no-store"
        };

        if (payload !== null) {
            options.headers = {
                "Content-Type": "application/json"
            };

            options.body = JSON.stringify(payload);
        }

        const response = await fetch(url, options);

        let data;

        try {
            data = await response.json();
        } catch (error) {
            throw new Error("The server returned an invalid response.");
        }

        if (!response.ok) {
            throw new Error(
                data.error || "The database request failed."
            );
        }

        return data;
    }

    async function loadSavedData() {
        if (saveButton) {
            saveButton.disabled = true;
        }

        try {
            const [actionData, feedbackData] = await Promise.all([
                apiRequest(actionUrl),
                apiRequest(feedbackUrl)
            ]);

            const savedSteps = new Map(
                actionData.steps.map(item => [
                    item.key,
                    item.completed
                ])
            );

            checkboxes.forEach(checkbox => {
                const stepKey = checkbox.dataset.stepKey;

                checkbox.checked =
                    savedSteps.get(stepKey) === true;
            });

            updateProgress();

            if (feedbackStatus) {
                if (feedbackData.response === "yes") {
                    feedbackStatus.textContent =
                        "Saved feedback: Yes";

                } else if (feedbackData.response === "no") {
                    feedbackStatus.textContent =
                        "Saved feedback: No";

                } else {
                    feedbackStatus.textContent = "";
                }
            }

        } catch (error) {
            if (saveStatus) {
                saveStatus.textContent =
                    `Unable to load saved data: ${error.message}`;
            }

            if (feedbackStatus) {
                feedbackStatus.textContent =
                    "Saved feedback could not be loaded.";
            }

        } finally {
            if (saveButton) {
                saveButton.disabled = false;
            }
        }
    }

    checkboxes.forEach(checkbox => {
        checkbox.addEventListener("change", () => {
            updateProgress();

            if (saveStatus) {
                saveStatus.textContent = "Unsaved changes";
            }
        });
    });

    if (saveButton) {
        saveButton.addEventListener("click", async () => {

            const completedKeys = checkboxes
                .filter(checkbox => checkbox.checked)
                .map(checkbox => checkbox.dataset.stepKey);

            saveButton.disabled = true;

            if (saveStatus) {
                saveStatus.textContent = "Saving checklist...";
            }

            try {
                await apiRequest(actionUrl, "POST", {
                    completed_keys: completedKeys
                });

                if (saveStatus) {
                    saveStatus.textContent =
                        "Checklist saved successfully to the database!";
                }

            } catch (error) {
                if (saveStatus) {
                    saveStatus.textContent =
                        `Unable to save checklist: ${error.message}`;
                }

            } finally {
                saveButton.disabled = false;
            }
        });
    }

    async function saveFeedback(choice) {

        if (feedbackStatus) {
            feedbackStatus.textContent = "Saving feedback...";
        }

        if (yesButton) {
            yesButton.disabled = true;
        }

        if (noButton) {
            noButton.disabled = true;
        }

        try {
            await apiRequest(feedbackUrl, "POST", {
                response: choice
            });

            const displayChoice =
                choice === "yes" ? "Yes" : "No";

            if (feedbackStatus) {
                feedbackStatus.textContent =
                    `Your ${displayChoice} feedback was saved to the database.`;
            }

        } catch (error) {
            if (feedbackStatus) {
                feedbackStatus.textContent =
                    `Unable to save feedback: ${error.message}`;
            }

        } finally {
            if (yesButton) {
                yesButton.disabled = false;
            }

            if (noButton) {
                noButton.disabled = false;
            }
        }
    }

    if (yesButton) {
        yesButton.addEventListener("click", () => {
            saveFeedback("yes");
        });
    }

    if (noButton) {
        noButton.addEventListener("click", () => {
            saveFeedback("no");
        });
    }

    updateProgress();
    loadSavedData();

});

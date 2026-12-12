

document.addEventListener("DOMContentLoaded", () => {

    // Smooth navigation active state
    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            document.querySelectorAll(".nav-link").forEach(item => {
                item.classList.remove("active");
            });

            link.classList.add("active");
        });
    });

    // Automatically hide flash messages
    const flashMessages = document.querySelectorAll(".flash");

    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.transition = "opacity 0.5s ease";
            message.style.opacity = "0";

            setTimeout(() => message.remove(), 500);
        }, 4000);
    });

    // Bug report form validation
    const bugForm = document.querySelector(".form-panel form");

    if (bugForm) {
        const titleInput = bugForm.querySelector(
            'input[name="title"]'
        );

        const descriptionInput = bugForm.querySelector(
            'textarea[name="description"]'
        );

        const submitButton = bugForm.querySelector(
            'button[type="submit"], input[type="submit"]'
        );

        function showError(input, message) {
            const error = document.createElement("small");
            error.className = "form-error";
            error.textContent = message;

            input.insertAdjacentElement("afterend", error);
            input.setAttribute("aria-invalid", "true");
        }

        function clearErrors() {
            bugForm.querySelectorAll(".form-error").forEach(error => {
                error.remove();
            });

            bugForm.querySelectorAll('[aria-invalid="true"]').forEach(input => {
                input.removeAttribute("aria-invalid");
            });
        }

        bugForm.addEventListener("submit", event => {
            clearErrors();

            let hasError = false;

            if (titleInput && !titleInput.value.trim()) {
                showError(titleInput, "Please enter a bug title.");
                hasError = true;
            }

            if (descriptionInput && !descriptionInput.value.trim()) {
                showError(descriptionInput, "Please enter a description.");
                hasError = true;
            }

            if (hasError) {
                event.preventDefault();
                return;
            }

            // Prevent accidental double submission
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.textContent = "Submitting...";
            }
        });

        [titleInput, descriptionInput].forEach(input => {
            if (input) {
                input.addEventListener("input", () => {
                    const nextError = input.nextElementSibling;

                    if (nextError && nextError.classList.contains("form-error")) {
                        nextError.remove();
                    }

                    input.removeAttribute("aria-invalid");
                });
            }
        });
    }

});

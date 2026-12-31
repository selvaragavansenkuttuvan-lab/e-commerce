// Update the cart as soon as a quantity changes.
document.querySelectorAll(".auto-submit").forEach((input) => {
  input.addEventListener("change", () => {
    if (input.reportValidity()) input.form.submit();
  });
});

// Prevent double submissions (for example, placing the same order twice).
document.querySelectorAll('form[method="post"]').forEach((form) => {
  form.addEventListener("submit", () => {
    form.querySelectorAll("button").forEach((button) => (button.disabled = true));
  });
});

// Re-enable buttons when the page is restored with the Back button.
window.addEventListener("pageshow", () => {
  document.querySelectorAll("button:disabled").forEach((button) => (button.disabled = false));
});

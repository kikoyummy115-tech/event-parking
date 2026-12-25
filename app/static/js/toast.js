document.addEventListener("DOMContentLoaded", () => {
  const toasts = document.querySelectorAll(".flash-toast");

  toasts.forEach((toast) => {
    setTimeout(() => {
      toast.classList.add("opacity-0"); // Start fade out
      setTimeout(() => toast.remove(), 500); // Remove from DOM after fade finishes
    }, 5000); // 5000ms = 5 seconds
  });
});

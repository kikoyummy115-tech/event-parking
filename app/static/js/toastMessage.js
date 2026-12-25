function dismissToast(toastElement) {
  if (!toastElement) return;

  toastElement.classList.add("opacity-0", "-translate-y-4", "scale-95");

  setTimeout(() => {
    toastElement.remove();

    const container = document.getElementById("toast-container");
    if (container && container.children.length === 0) {
      container.remove();
    }
  }, 300);
}

document.addEventListener("DOMContentLoaded", () => {
  const toasts = document.querySelectorAll(".toast-card");

  toasts.forEach((toast, index) => {
    setTimeout(
      () => {
        dismissToast(toast);
      },
      4000 + index * 500,
    );
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const carousel = document.getElementById("auto-carousel");
  const slides = carousel.querySelectorAll(".carousel-item");
  let currentIndex = 0;
  const intervalTime = 3000; // 3 seconds

  const nextSlide = () => {
    currentIndex = (currentIndex + 1) % slides.length;
    carousel.scrollTo({
      left: slides[currentIndex].offsetLeft,
      behavior: "smooth",
    });
  };

  let slideInterval = setInterval(nextSlide, intervalTime);

  // Pause auto-slide when hovering over the carousel
  carousel.addEventListener("mouseenter", () => clearInterval(slideInterval));
  carousel.addEventListener("mouseleave", () => {
    slideInterval = setInterval(nextSlide, intervalTime);
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.querySelector(".search-input");
  const searchBtn = document.querySelector(".search-btn");

  if (searchBtn && searchInput) {
    searchBtn.addEventListener("click", () => {
      const query = searchInput.value.trim();
      if (query.startsWith("http")) {
        // It's a URL, go to dashboard and track it
        window.location.href = `dashboard.html?track=${encodeURIComponent(query)}`;
      } else {
        // It's a search term, just go to products
        window.location.href = `products.html?q=${encodeURIComponent(query)}`;
      }
    });

    // Allow Enter key
    searchInput.addEventListener("keypress", (e) => {
      if (e.key === "Enter") searchBtn.click();
    });
  }
});

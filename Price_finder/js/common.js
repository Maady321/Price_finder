window.addEventListener("DOMContentLoaded", () => {
  // Initialize icons
  if (typeof lucide !== "undefined") {
    lucide.createIcons();
  }

  // Auth Protection
  const protectedPages = ["dashboard.html", "products.html", "compare.html"];
  const currentPage = window.location.pathname.split("/").pop();

  if (protectedPages.includes(currentPage)) {
    if (typeof api !== "undefined" && !api.getToken()) {
      window.location.href = "login.html";
    }
  }
});

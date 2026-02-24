document.addEventListener("DOMContentLoaded", async () => {
  const trackBtn = document.getElementById("trackBtn");
  const trackUrlInput = document.getElementById("trackUrlInput");
  const productGrid = document.querySelector(".trending .product-grid");
  const priceDropList = document.querySelector(".price-drop-list");
  const logoutBtn = document.getElementById("logoutBtn");

  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      api.clearToken();
      window.location.href = "login.html";
    });
  }

  // Load dashboard data
  async function refreshDashboard() {
    try {
      const summary = await api.getDashboardSummary();
      renderDashboard(summary);
    } catch (error) {
      console.error("Error refreshing dashboard:", error);
    }
  }

  function renderDashboard(summary) {
    // 1. Render Recent Activity in Trending section
    const products = summary.recent_activity;
    if (products.length === 0) {
      productGrid.innerHTML =
        '<p style="grid-column: 1/-1; text-align: center; color: #9CA3AF; padding: 2rem;">No products tracked yet. Paste a link above to start!</p>';
    } else {
      productGrid.innerHTML = products
        .map(
          (p) => `
            <div class="product-card">
                <img src="${p.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300"}" alt="${p.title}" class="product-image">
                <div class="product-body">
                    <h3 class="product-name">${p.title}</h3>
                    <div class="product-footer">
                        <span class="product-price">₹${p.current_price || "---"}</span>
                        <a href="${p.url}" target="_blank" style="font-size: 0.75rem; color: #3B82F6;">View Original</a>
                    </div>
                </div>
            </div>
        `,
        )
        .join("");
    }

    // 2. Render Price Drops
    const drops = summary.top_drops;
    if (drops.length === 0) {
      priceDropList.innerHTML =
        '<p style="text-align: center; color: #9CA3AF;">No significant drops yet.</p>';
    } else {
      priceDropList.innerHTML = drops
        .map(
          (d) => `
            <div class="price-drop-item">
                <span class="item-name">${d.title}</span>
                <div class="item-prices">
                    <span class="old-price" style="text-decoration: line-through; font-size: 0.8rem; color: #9CA3AF;">₹${d.old_price}</span>
                    <span class="new-price">₹${d.new_price}</span>
                    <span class="drop-percent" style="background: #DEF7EC; color: #059669;">
                        -${d.drop_percentage}%
                    </span>
                </div>
            </div>
        `,
        )
        .join("");
    }
  }

  // Handle tracking
  trackBtn.addEventListener("click", async () => {
    const url = trackUrlInput.value.trim();
    if (!url) return;

    trackBtn.disabled = true;
    trackBtn.innerText = "Scraping...";

    try {
      await api.addProduct(url);
      trackUrlInput.value = "";
      alert(
        "Product added successfully! We are scraping the latest price now.",
      );
      await refreshDashboard();
    } catch (error) {
      alert("Error: " + error.message);
    } finally {
      trackBtn.disabled = false;
      trackBtn.innerText = "Track";
    }
  });

  // Initial load
  refreshDashboard();

  // Handle query params (from landing page)
  const urlParams = new URLSearchParams(window.location.search);
  const trackUrl = urlParams.get("track");
  if (trackUrl) {
    trackUrlInput.value = trackUrl;
    trackBtn.click();
    // Clear param without reload
    window.history.replaceState({}, document.title, window.location.pathname);
  }
});

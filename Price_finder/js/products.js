document.addEventListener("DOMContentLoaded", async () => {
  const productGrid = document.querySelector(".product-grid");
  const searchInput = document.querySelector(".search-within input");

  async function loadProducts() {
    try {
      const products = await api.getProducts();
      renderProducts(products);
    } catch (error) {
      console.error("Error loading products:", error);
    }
  }

  function renderProducts(products) {
    if (products.length === 0) {
      productGrid.innerHTML =
        '<p style="grid-column: 1/-1; text-align: center; color: #9CA3AF; padding: 4rem;">No products found. Start tracking by pasting a URL in the dashboard!</p>';
      return;
    }

    productGrid.innerHTML = products
      .map(
        (p) => `
            <div class="product-card">
                <img src="${p.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300"}" 
                     alt="${p.title}" class="product-image">
                <div class="product-info">
                    <h3 class="product-name">${p.title}</h3>
                    <p class="product-qty">Last checked: ${new Date(p.updated_at).toLocaleDateString()}</p>
                    <div class="price-row">
                        <span class="product-price">₹${p.current_price || "---"}</span>
                        <span class="vendor-label" style="text-transform: capitalize;">${p.url.includes("zepto") ? "Zepto" : p.url.includes("blinkit") ? "Blinkit" : "Retailer"}</span>
                    </div>
                </div>
                <label class="compare-check" onclick="window.location.href='compare.html?id=${p.id}'" style="cursor: pointer; color: #3B82F6;">
                    View Detailed History
                </label>
            </div>
        `,
      )
      .join("");
  }

  // Basic search filtering
  searchInput?.addEventListener("input", (e) => {
    const term = e.target.value.toLowerCase();
    const cards = productGrid.querySelectorAll(".product-card");
    cards.forEach((card) => {
      const name = card.querySelector(".product-name").innerText.toLowerCase();
      card.style.display = name.includes(term) ? "block" : "none";
    });
  });

  loadProducts();
});

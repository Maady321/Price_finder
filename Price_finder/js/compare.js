document.addEventListener("DOMContentLoaded", async () => {
  const urlParams = new URLSearchParams(window.location.search);
  const productId = urlParams.get("id");

  if (!productId) {
    console.error("No product ID provided");
    return;
  }

  const titleElement = document.querySelector(".product-title");
  const mainImg = document.querySelector(".product-large-img img");
  const appPrice = document.querySelector(".compare-card .compare-price");

  try {
    const product = await api.getHistory(productId);

    // Update Title & Image
    if (titleElement) titleElement.innerText = product.title;
    if (mainImg && product.image_url) mainImg.src = product.image_url;

    // Update price in cards (Mocking comparison for now)
    if (appPrice) appPrice.innerText = `₹${product.current_price}`;

    // Localization Note: Since we scrape specific URLs,
    // true "Comparison" requires searching multiple platforms for the SAME product name.
    // For now, we show the history of the tracked product.
  } catch (error) {
    console.error("Error loading history:", error);
  }
});

const API_BASE_URL = "http://localhost:8000/api/v1";

const api = {
  getToken() {
    return localStorage.getItem("token");
  },

  setToken(token) {
    localStorage.setItem("token", token);
  },

  clearToken() {
    localStorage.removeItem("token");
  },

  async request(endpoint, options = {}) {
    const token = this.getToken();
    const headers = {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (response.status === 401 || response.status === 403) {
      // Token expired or invalid
      this.clearToken();
      if (!window.location.pathname.includes("login.html")) {
        window.location.href = "login.html";
      }
    }

    if (!response.ok) {
      const error = await response
        .json()
        .catch(() => ({ detail: "Network error" }));
      throw new Error(error.detail || "Request failed");
    }

    return response.json();
  },

  async login(email, password) {
    // OAuth2 login uses form data
    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    const response = await fetch(`${API_BASE_URL}/login/access-token`, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Login failed");
    }

    const data = await response.json();
    this.setToken(data.access_token);
    return data;
  },

  async register(email, password, fullName) {
    return this.request("/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
  },

  async getProducts() {
    return this.request("/products");
  },

  async addProduct(url, targetPrice = 0) {
    return this.request("/products", {
      method: "POST",
      body: JSON.stringify({
        url,
        title: "Detecting...",
        target_price: targetPrice,
      }),
    });
  },

  async getHistory(productId) {
    return this.request(`/products/${productId}`);
  },

  async getDashboardSummary() {
    return this.request("/dashboard/summary");
  },
};

window.api = api;

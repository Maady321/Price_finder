document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");

  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("email").value;
      const password = document.getElementById("password").value;
      const btn = loginForm.querySelector("button");

      btn.disabled = true;
      btn.innerText = "Signing in...";

      try {
        await api.login(email, password);
        window.location.href = "dashboard.html";
      } catch (error) {
        alert("Login failed: " + error.message);
        btn.disabled = false;
        btn.innerText = "Sign in";
      }
    });
  }
});

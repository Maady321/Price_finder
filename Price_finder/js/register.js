document.addEventListener("DOMContentLoaded", () => {
  const registerForm = document.querySelector("form");

  if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("email").value;
      const password = document.getElementById("password").value;
      const confirmPassword = document.getElementById("confirm-password").value;
      const btn = registerForm.querySelector("button");

      if (password !== confirmPassword) {
        alert("Passwords do not match");
        return;
      }

      btn.disabled = true;
      btn.innerText = "Creating account...";

      try {
        await api.register(email, password, email.split("@")[0]);
        alert("Account created! Please login.");
        window.location.href = "login.html";
      } catch (error) {
        alert("Registration failed: " + error.message);
        btn.disabled = false;
        btn.innerText = "Create account";
      }
    });
  }
});

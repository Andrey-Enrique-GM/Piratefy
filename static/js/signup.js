document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("signup-form");
  if (!form) return;

  const btn = document.getElementById("btn-signup");
  const EMAIL_REGEX = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const nombre = document.getElementById("user-name").value.trim();
    const email = document.getElementById("user-email").value.trim();
    const password = document.getElementById("user-password").value;
    const password2 = document.getElementById("user-password2").value;

    if (!nombre || !email || !password || !password2) {
      return Swal.fire("Atención", "Debe completar todos los campos.", "warning");
    }

    if (!EMAIL_REGEX.test(email)) {
      return Swal.fire("Atención", "Ingrese un correo electrónico válido.", "warning");
    }

    if (password.length < 6) {
      return Swal.fire("Atención", "La contraseña debe tener al menos 6 caracteres.", "warning");
    }

    if (password !== password2) {
      return Swal.fire("Atención", "Las contraseñas no coinciden.", "warning");
    }

    // Evita registrar dos veces si se hace doble clic
    btn.disabled = true;

    try {
      const res = await fetch("/api/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ nombre, email, password })
      });

      // Si el servidor no respondió JSON (p. ej. error interno), data queda en null
      const data = await res.json().catch(() => null);

      if (data && data.success) {
        await Swal.fire("¡Listo!", data.message, "success");
        window.location.href = "/login";
        return;
      }

      const mensaje = data && data.message
        ? data.message
        : "Ocurrió un error inesperado. Intenta de nuevo.";
      Swal.fire("Error", mensaje, "error");
    } catch (err) {
      Swal.fire("Error", "No se pudo conectar con el servidor.", "error");
    } finally {
      btn.disabled = false;
    }
  });
});
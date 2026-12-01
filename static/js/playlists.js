document.addEventListener('DOMContentLoaded', () => {
    const btnAbrir = document.getElementById('btnNuevaPlaylist');
    const modal = document.getElementById('modalCrearPlaylist');
    const btnCerrar = document.getElementById('btnCerrarModal');
    const btnCancelar = document.getElementById('btnCancelarModal');
    const form = document.getElementById('formCrearPlaylist');
    const inputNombre = document.getElementById('inputNombrePlaylist');
    const errorText = document.getElementById('errorCrearPlaylist');

    if (!btnAbrir || !modal || !form) return;

    function abrirModal() {
        errorText.textContent = '';
        inputNombre.value = '';
        modal.classList.add('is-open');
        inputNombre.focus();
    }

    function cerrarModal() {
        modal.classList.remove('is-open');
    }

    btnAbrir.addEventListener('click', abrirModal);
    btnCerrar.addEventListener('click', cerrarModal);
    btnCancelar.addEventListener('click', cerrarModal);

    modal.addEventListener('click', (e) => {
        if (e.target === modal) cerrarModal();
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal.classList.contains('is-open')) {
            cerrarModal();
        }
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorText.textContent = '';

        const nombre = inputNombre.value.trim();
        if (!nombre) {
            errorText.textContent = 'Escribe un nombre para la playlist.';
            return;
        }

        try {
            const res = await fetch('/api/playlists', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ nombre })
            });
            const data = await res.json();

            if (!res.ok || !data.success) {
                errorText.textContent = data.message || 'Error al crear la playlist.';
                return;
            }

            window.location.reload();
        } catch (err) {
            errorText.textContent = 'Error de conexión con el servidor.';
        }
    });
});
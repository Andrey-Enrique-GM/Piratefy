document.addEventListener("DOMContentLoaded", () => {
    const audioPlayer = document.getElementById("global-audio");
    const trackRows = document.querySelectorAll(".track-row");
    let currentRow = null;

    // Menú desplegable de usuario
    const userMenu = document.getElementById("userMenu");
    const userMenuBtn = document.getElementById("userMenuBtn");

    if (userMenu && userMenuBtn) {
        userMenuBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            const isOpen = userMenu.classList.toggle("is-open");
            userMenuBtn.setAttribute("aria-expanded", isOpen);
        });

        document.addEventListener("click", (e) => {
            if (!userMenu.contains(e.target)) {
                userMenu.classList.remove("is-open");
                userMenuBtn.setAttribute("aria-expanded", "false");
            }
        });

        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && userMenu.classList.contains("is-open")) {
                userMenu.classList.remove("is-open");
                userMenuBtn.setAttribute("aria-expanded", "false");
            }
        });
    }

    // Elementos del modal de playlists
    const modal = document.getElementById("modalAgregarPlaylist");
    const btnCerrarModal = document.getElementById("btnCerrarAddModal");
    const btnCancelarModal = document.getElementById("btnCancelarAddModal");
    const formAgregar = document.getElementById("formAgregarPlaylist");
    const modalSongTitle = document.getElementById("modalSongTitle");
    const errorAgregar = document.getElementById("errorAgregarPlaylist");
    let selectedSongId = null;
    let selectedSaveBtn = null;

    function cerrarModalPlaylist() {
        if (modal) modal.classList.remove("is-open");
        selectedSongId = null;
        selectedSaveBtn = null;
    }

    if (btnCerrarModal) btnCerrarModal.addEventListener("click", cerrarModalPlaylist);
    if (btnCancelarModal) btnCancelarModal.addEventListener("click", cerrarModalPlaylist);
    if (modal) {
        modal.addEventListener("click", (e) => {
            if (e.target === modal) cerrarModalPlaylist();
        });
    }

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal && modal.classList.contains("is-open")) {
            cerrarModalPlaylist();
        }
    });

    trackRows.forEach((row) => {
        const playBtn = row.querySelector(".play-btn");
        const saveBtn = row.querySelector(".save-btn");
        const audioSrc = row.getAttribute("data-audio");
        const songId = row.getAttribute("data-song-id");
        const songTitle = row.querySelector(".song-title")?.textContent || "";
        const songArtist = row.querySelector(".song-artist")?.textContent || "";

        // Reproducir / Pausar con el botón izquierdo
        if (playBtn) {
            playBtn.addEventListener("click", () => {
                if (currentRow === row) {
                    if (audioPlayer.paused) {
                        audioPlayer.play();
                        row.classList.add("is-playing");
                        playBtn.title = "Pausar";
                    } else {
                        audioPlayer.pause();
                        row.classList.remove("is-playing");
                        playBtn.title = "Reproducir";
                    }
                    return;
                }

                // Detener la fila anterior si había una sonando
                if (currentRow) {
                    currentRow.classList.remove("is-playing");
                    const prevBtn = currentRow.querySelector(".play-btn");
                    if (prevBtn) prevBtn.title = "Reproducir";
                }

                // Cargar y reproducir la nueva canción
                currentRow = row;
                audioPlayer.src = audioSrc;
                audioPlayer.play();
                row.classList.add("is-playing");
                playBtn.title = "Pausar";
            });
        }

        // Abrir modal para agregar/quitar canción en playlists
        if (saveBtn && modal) {
            saveBtn.addEventListener("click", async () => {
                selectedSongId = songId;
                selectedSaveBtn = saveBtn;
                errorAgregar.textContent = "";
                modalSongTitle.textContent = `${songTitle} • ${songArtist}`;

                // Limpiar checkboxes previos
                const checkboxes = modal.querySelectorAll('input[name="playlist_ids"]');
                checkboxes.forEach((cb) => (cb.checked = false));

                modal.classList.add("is-open");

                try {
                    const res = await fetch(`/api/canciones/${songId}/playlists`);
                    const data = await res.json();
                    if (res.ok && data.success) {
                        const savedIds = new Set(data.playlist_ids.map(String));
                        checkboxes.forEach((cb) => {
                            cb.checked = savedIds.has(cb.value);
                        });
                    }
                } catch (err) {
                    errorAgregar.textContent = "No se pudieron cargar tus playlists.";
                }
            });
        }
    });

    if (formAgregar) {
        formAgregar.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (!selectedSongId) return;

            errorAgregar.textContent = "";
            const checkedBoxes = modal.querySelectorAll('input[name="playlist_ids"]:checked');
            const playlistIds = Array.from(checkedBoxes).map((cb) => Number(cb.value));

            try {
                const res = await fetch(`/api/canciones/${selectedSongId}/playlists`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ playlist_ids: playlistIds })
                });
                const data = await res.json();

                if (!res.ok || !data.success) {
                    errorAgregar.textContent = data.message || "Error al guardar.";
                    return;
                }

                if (selectedSaveBtn) {
                    selectedSaveBtn.classList.toggle("is-saved", data.saved);
                    selectedSaveBtn.title = data.saved ? "Guardada en tu biblioteca" : "Agregar a playlist";
                }

                cerrarModalPlaylist();
            } catch (err) {
                errorAgregar.textContent = "Error de conexión con el servidor.";
            }
        });
    }

    // Limpiar el estado cuando termine la canción
    if (audioPlayer) {
        audioPlayer.addEventListener("ended", () => {
            if (currentRow) {
                currentRow.classList.remove("is-playing");
                const btn = currentRow.querySelector(".play-btn");
                if (btn) btn.title = "Reproducir";
                currentRow = null;
            }
        });
    }
});

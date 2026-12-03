document.addEventListener("DOMContentLoaded", () => {
    const card = document.querySelector(".catalog-card[data-playlist-id]");
    if (!card) return;

    const playlistId = card.getAttribute("data-playlist-id");
    const btnEliminar = document.getElementById("btnEliminarPlaylist");
    const tbody = document.getElementById("playlistTracksBody");
    const songCountText = document.getElementById("songCountText");
    const audioPlayer = document.getElementById("global-audio");

    if (btnEliminar) {
        btnEliminar.addEventListener("click", async () => {
            const confirmar = confirm("¿Seguro que quieres eliminar esta playlist?");
            if (!confirmar) return;

            try {
                const res = await fetch(`/api/playlists/${playlistId}`, {
                    method: "DELETE"
                });
                const data = await res.json();

                if (res.ok && data.success) {
                    window.location.href = "/playlists";
                } else {
                    alert(data.message || "No se pudo eliminar la playlist.");
                }
            } catch (err) {
                alert("Error de conexión con el servidor.");
            }
        });
    }

    if (tbody) {
        tbody.addEventListener("click", async (e) => {
            const removeBtn = e.target.closest(".remove-track-btn");
            if (!removeBtn) return;

            const row = removeBtn.closest(".track-row");
            const songId = row.getAttribute("data-song-id");

            try {
                const res = await fetch(`/api/playlists/${playlistId}/canciones/${songId}`, {
                    method: "DELETE"
                });
                const data = await res.json();

                if (!res.ok || !data.success) {
                    alert(data.message || "No se pudo quitar la canción.");
                    return;
                }

                // Si esa canción estaba sonando, detenerla
                if (row.classList.contains("is-playing") && audioPlayer) {
                    audioPlayer.pause();
                    audioPlayer.src = "";
                }

                row.remove();

                // Reenumerar filas y actualizar contador
                const remainingRows = tbody.querySelectorAll(".track-row");
                remainingRows.forEach((r, idx) => {
                    const num = r.querySelector(".track-num");
                    if (num) num.textContent = idx + 1;
                });

                if (songCountText) {
                    songCountText.textContent = remainingRows.length;
                }

                if (remainingRows.length === 0) {
                    tbody.innerHTML = `
                        <tr id="emptyPlaylistRow">
                            <td colspan="4" class="empty-message">Esta playlist aún no tiene canciones. Agrégalas desde el inicio con el botón +.</td>
                        </tr>
                    `;
                }
            } catch (err) {
                alert("Error de conexión con el servidor.");
            }
        });
    }
});
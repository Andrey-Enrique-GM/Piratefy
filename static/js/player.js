document.addEventListener("DOMContentLoaded", () => {
    const dataEl = document.getElementById("canciones-data");
    const player = document.querySelector(".player");
    if (!dataEl || !player) return;

    const canciones = JSON.parse(dataEl.textContent);
    if (!canciones.length) return;

    // ---------- Elementos ----------
    const audio = document.getElementById("audio");
    const coverImg = document.getElementById("cover-img");
    const titleEl = document.getElementById("track-title");
    const artistEl = document.getElementById("track-artist");
    const statusEl = document.getElementById("player-status");
    const likeBtn = document.getElementById("btn-like");
    const playBtn = document.getElementById("btn-play");
    const prevBtn = document.getElementById("btn-prev");
    const nextBtn = document.getElementById("btn-next");
    const shuffleBtn = document.getElementById("btn-shuffle");
    const repeatBtn = document.getElementById("btn-repeat");
    const progressEl = document.getElementById("progress");
    const progressFill = document.getElementById("progress-fill");
    const progressThumb = document.getElementById("progress-thumb");
    const timeCurrent = document.getElementById("time-current");
    const timeTotal = document.getElementById("time-total");
    const waveEl = document.getElementById("wave");
    const items = Array.from(document.querySelectorAll(".queue-item"));

    // ---------- Estado ----------
    let index = 0;
    let shuffle = false;
    let repeat = "off"; // "off" | "all" | "one"
    const liked = new Set();

    if (canciones.length === 1) player.classList.add("solo");

    // ---------- Utilidades ----------
    const formatTime = (s) => {
        if (!isFinite(s)) return "0:00";
        const m = Math.floor(s / 60);
        const sec = Math.floor(s % 60);
        return `${m}:${String(sec).padStart(2, "0")}`;
    };

    // Ondas decorativas: alturas fijas (no aleatorias) para que no cambien al recargar
    function buildWave() {
        const isDesktop = window.innerWidth >= 900;
        const BARS = isDesktop ? 64 : 44;

        waveEl.innerHTML = ""; // limpia antes de reconstruir
        for (let i = 0; i < BARS; i++) {
            const bar = document.createElement("span");
            const h = 28 + Math.abs(Math.sin(i * 1.7) * 42 + Math.sin(i * 0.55) * 30);
            bar.style.height = Math.min(100, h) + "%";
            waveEl.appendChild(bar);
        }
    }

    buildWave();
    let bars = Array.from(waveEl.children);

    function setProgress(pct) {
        const p = Math.min(1, Math.max(0, pct)) * 100;
        progressFill.style.width = p + "%";
        progressThumb.style.left = p + "%";
        const playedBars = Math.round((p / 100) * bars.length);
        bars.forEach((b, i) => b.classList.toggle("played", i < playedBars));
    }

    function tryPlay() {
        const p = audio.play();
        if (p && p.catch) p.catch(() => {}); // el navegador puede bloquear el autoplay
    }

    function togglePlay() {
        if (audio.paused) tryPlay();
        else audio.pause();
    }

    // ---------- Cargar una canción ----------
    function load(i, autoplay) {
        index = i;
        const c = canciones[i];

        titleEl.textContent = c.nombre;
        artistEl.textContent = c.artista;
        statusEl.textContent = "";

        if (c.portada_url) {
            coverImg.src = c.portada_url;
            coverImg.hidden = false;
        } else {
            coverImg.hidden = true;
            coverImg.removeAttribute("src");
        }

        const isLiked = liked.has(i);
        likeBtn.classList.toggle("is-liked", isLiked);
        likeBtn.setAttribute("aria-pressed", String(isLiked));

        items.forEach((el, k) => el.classList.toggle("is-active", k === i));

        timeCurrent.textContent = "0:00";
        timeTotal.textContent = "0:00";
        setProgress(0);

        audio.src = c.archivo_audio;
        if (autoplay) tryPlay();
    }

    // ---------- Anterior / siguiente ----------
    function advance(fromEnd) {
        const total = canciones.length;
        let n;

        if (shuffle && total > 1) {
            do {
                n = Math.floor(Math.random() * total);
            } while (n === index);
        } else {
            n = index + 1;
            if (n >= total) {
                if (fromEnd && repeat !== "all") {
                    // Terminó la última canción y no hay repetición: se queda al inicio
                    audio.currentTime = 0;
                    setProgress(0);
                    return;
                }
                n = 0;
            }
        }
        load(n, true);
    }

    function back() {
        // Como en cualquier reproductor: si ya avanzó, vuelve al inicio de la canción
        if (audio.currentTime > 3 || canciones.length === 1) {
            audio.currentTime = 0;
            return;
        }
        load(index === 0 ? canciones.length - 1 : index - 1, true);
    }

    // ---------- Eventos del audio ----------
    audio.addEventListener("loadedmetadata", () => {
        timeTotal.textContent = formatTime(audio.duration);
    });

    audio.addEventListener("timeupdate", () => {
        if (!isFinite(audio.duration) || audio.duration === 0) return;
        timeCurrent.textContent = formatTime(audio.currentTime);
        setProgress(audio.currentTime / audio.duration);
    });

    audio.addEventListener("play", () => player.classList.add("is-playing"));
    audio.addEventListener("pause", () => player.classList.remove("is-playing"));

    audio.addEventListener("ended", () => {
        if (repeat === "one") {
            audio.currentTime = 0;
            tryPlay();
            return;
        }
        advance(true);
    });

    audio.addEventListener("error", () => {
        player.classList.remove("is-playing");
        statusEl.textContent = "No se encontró el archivo de audio de esta canción.";
    });

    coverImg.addEventListener("error", () => {
        coverImg.hidden = true; // se queda el ♪ de fondo
    });

    // ---------- Controles ----------
    playBtn.addEventListener("click", togglePlay);
    prevBtn.addEventListener("click", back);
    nextBtn.addEventListener("click", () => {
        if (canciones.length === 1) {
            audio.currentTime = 0;
            return;
        }
        advance(false);
    });

    shuffleBtn.addEventListener("click", () => {
        shuffle = !shuffle;
        shuffleBtn.classList.toggle("is-on", shuffle);
        shuffleBtn.setAttribute("aria-pressed", String(shuffle));
    });

    const repeatLabels = {
        off: "Repetir: desactivado",
        all: "Repetir: todas",
        one: "Repetir: una canción",
    };
    repeatBtn.addEventListener("click", () => {
        repeat = repeat === "off" ? "all" : repeat === "all" ? "one" : "off";
        repeatBtn.classList.toggle("is-on", repeat !== "off");
        repeatBtn.classList.toggle("is-one", repeat === "one");
        repeatBtn.setAttribute("aria-label", repeatLabels[repeat]);
        repeatBtn.title = repeatLabels[repeat];
    });

    likeBtn.addEventListener("click", () => {
        if (liked.has(index)) liked.delete(index);
        else liked.add(index);
        const isLiked = liked.has(index);
        likeBtn.classList.toggle("is-liked", isLiked);
        likeBtn.setAttribute("aria-pressed", String(isLiked));
    });

    // Clic en la barra o en las ondas para saltar a ese punto
    function seekFrom(el) {
        el.addEventListener("click", (e) => {
            if (!isFinite(audio.duration) || audio.duration === 0) return;
            const rect = el.getBoundingClientRect();
            const pct = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
            audio.currentTime = pct * audio.duration;
        });
    }
    seekFrom(progressEl);
    seekFrom(waveEl);

    // Lista de resultados: clic en una fila la reproduce (o pausa si ya es la actual)
    items.forEach((el, k) => {
        el.addEventListener("click", () => {
            if (k === index) togglePlay();
            else load(k, true);
        });
        const thumb = el.querySelector(".thumb img");
        if (thumb) thumb.addEventListener("error", () => { thumb.hidden = true; });
    });

    // ---------- Inicio ----------
    load(0, player.dataset.autoplay === "true");
});

let waveResizeTimer;
window.addEventListener("resize", () => {
    clearTimeout(waveResizeTimer);
    waveResizeTimer = setTimeout(() => {
        buildWave();
        bars = Array.from(waveEl.children);
        // Repinta el progreso actual sobre la nueva ola
        if (isFinite(audio.duration) && audio.duration > 0) {
            setProgress(audio.currentTime / audio.duration);
        }
    }, 200);
});
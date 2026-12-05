import os
import re
from flask import Flask, render_template, redirect, url_for, session, jsonify, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from persistence import get_db_connection
from entities.usuario import Usuario
from entities.busqueda import Busqueda
from entities.playlist import Playlist
from entities.playlist_cancion import PlaylistCancion
from werkzeug.security import generate_password_hash



# Límites que coinciden con las columnas de la tabla `usuarios`
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_NOMBRE = 100
MAX_EMAIL = 150
MIN_PASSWORD = 6
MAX_PASSWORD = 128


def crear_app():
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key")

    login_manager = LoginManager(app)
    login_manager.login_view = "signin"
    login_manager.login_message = "Inicia sesión para continuar."

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.get_by_id(int(user_id))

    
    @app.route("/")
    def home():
        return render_template("home.html")


    @app.route("/entrar", methods=["POST"])
    def entrar():
        session["entro"] = True
        return redirect(url_for("index"))


    @app.route("/inicio")
    @login_required
    def index():
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT 
                        c.id,
                        c.nombre AS titulo,
                        c.archivo_audio,
                        a.nombre AS artista,
                        al.nombre AS album,
                        al.portada_url
                    FROM canciones c
                    INNER JOIN artistas a ON c.artista_id = a.id
                    LEFT JOIN albumes al ON c.album_id = al.id
                    ORDER BY c.id ASC
                    """
                )
                canciones = cursor.fetchall()
        finally:
            conn.close()

        user_playlists = Playlist.get_by_user(current_user.id)
        canciones_guardadas = PlaylistCancion.get_saved_song_ids_by_user(current_user.id)

        return render_template(
            "index.html",
            canciones=canciones,
            playlists=user_playlists,
            canciones_guardadas=canciones_guardadas
        )
  

    @app.route("/login")
    def signin():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        return render_template("signin.html")


    @app.route("/api/login", methods=["POST"])
    def api_login():
        data = request.get_json(silent=True) or {}

        email = (data.get("email") or "").strip()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({
                "success": False,
                "message": "Debe ingresar su correo y su contraseña."
            }), 400

        usuario = Usuario.check_login(email, password)

        if usuario:
            login_user(usuario)
            return jsonify({
                "success": True,
                "message": "Sesión iniciada correctamente."
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": "Los datos de acceso ingresados no son correctos."
            }), 401


    @app.route("/signup")
    def signup():
        if current_user.is_authenticated:
            return redirect(url_for("buscador"))
        return render_template("signup.html")


    @app.route("/api/signup", methods=["POST"])
    def api_signup():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        nombre = data.get("nombre")
        email = data.get("email")
        password = data.get("password")

        # Los tres campos deben venir como texto
        if not all(isinstance(valor, str) for valor in (nombre, email, password)):
            return jsonify({
                "success": False,
                "message": "Debe completar todos los campos."
            }), 400

        nombre = nombre.strip()
        email = email.strip()

        if not nombre or not email or not password:
            return jsonify({
                "success": False,
                "message": "Debe completar todos los campos."
            }), 400

        if len(nombre) > MAX_NOMBRE:
            return jsonify({
                "success": False,
                "message": f"El nombre no puede tener más de {MAX_NOMBRE} caracteres."
            }), 400

        if len(email) > MAX_EMAIL or not EMAIL_REGEX.match(email):
            return jsonify({
                "success": False,
                "message": "Ingrese un correo electrónico válido."
            }), 400

        if len(password) < MIN_PASSWORD:
            return jsonify({
                "success": False,
                "message": f"La contraseña debe tener al menos {MIN_PASSWORD} caracteres."
            }), 400

        if len(password) > MAX_PASSWORD:
            return jsonify({
                "success": False,
                "message": f"La contraseña no puede tener más de {MAX_PASSWORD} caracteres."
            }), 400

        try:
            if Usuario.check_email_exists(email):
                return jsonify({
                    "success": False,
                    "message": "Ese correo ya está registrado."
                }), 409

            # Usuario.save guarda al usuario (con la contraseña hasheada)
            # y le crea su playlist "Tus Me Gusta".
            if not Usuario.save(nombre, email, password):
                # Si dos personas se registran a la vez con el mismo correo,
                # el UNIQUE de la base rechaza a la segunda: lo tratamos como duplicado.
                if Usuario.check_email_exists(email):
                    return jsonify({
                        "success": False,
                        "message": "Ese correo ya está registrado."
                    }), 409
                raise RuntimeError("No se pudo guardar el usuario")
        except Exception as e:
            print(f"Error en /api/signup: {e}")
            return jsonify({
                "success": False,
                "message": "No se pudo crear la cuenta. Intenta de nuevo más tarde."
            }), 500

        return jsonify({
            "success": True,
            "message": "Cuenta creada correctamente."
        }), 201


    @app.route("/logout", methods=["GET", "POST"])
    @login_required
    def logout():
        logout_user()
        session.clear()
        return redirect(url_for("signin"))


    @app.route("/buscador")
    @login_required
    def buscador():
        return render_template("search.html")


    @app.route("/buscar")
    @login_required
    def buscar():
        texto = request.args.get("q", "").strip()
        tipo = request.args.get("tipo")

        if tipo == "top":
            resultados = Busqueda.top_artists()
        elif tipo == "artista":
            resultados = Busqueda.by_artist(texto)
        elif tipo == "nombre":
            resultados = Busqueda.by_name(texto)
        else:
            por_artista = list(Busqueda.by_artist(texto) or [])
            if por_artista:
                tipo = "artista"
                ids = {c["id"] for c in por_artista}
                extra = [c for c in (Busqueda.by_name(texto) or []) if c["id"] not in ids]
                resultados = por_artista + extra
            else:
                tipo = "nombre"
                resultados = list(Busqueda.by_name(texto) or [])

        plantilla = "result.html" if tipo == "top" else "player.html"
        return render_template(plantilla, tipo=tipo, texto=texto, resultados=resultados)


    @app.route("/random")
    @login_required
    def random_song():
        cancion = Busqueda.random_song()
        resultados = [cancion] if cancion else []
        return render_template("player.html", tipo="aleatorio", texto="", resultados=resultados)


    @app.route("/playlists")
    @login_required
    def playlists():
        user_playlists = Playlist.get_by_user(current_user.id)
        return render_template("playlists.html", playlists=user_playlists)


    @app.route("/api/playlists", methods=["POST"])
    @login_required
    def api_crear_playlist():
        data = request.get_json(silent=True) or {}
        nombre = (data.get("nombre") or "").strip()

        if not nombre:
            return jsonify({
                "success": False,
                "message": "El nombre de la playlist es obligatorio."
            }), 400

        if len(nombre) > 100:
            return jsonify({
                "success": False,
                "message": "El nombre no puede superar los 100 caracteres."
            }), 400

        if nombre.lower() == "tus me gusta":
            return jsonify({
                "success": False,
                "message": "Ya existe una playlist llamada 'Tus Me Gusta'."
            }), 400

        nueva = Playlist.create(nombre, current_user.id)
        if not nueva:
            return jsonify({
                "success": False,
                "message": "No se pudo crear la playlist."
            }), 500

        return jsonify({
            "success": True,
            "playlist": nueva.to_dict()
        }), 201


    @app.route("/api/canciones/<int:cancion_id>/playlists", methods=["GET"])
    @login_required
    def api_get_cancion_playlists(cancion_id):
        playlist_ids = PlaylistCancion.get_playlist_ids_for_song(current_user.id, cancion_id)
        return jsonify({
            "success": True,
            "playlist_ids": playlist_ids
        }), 200


    @app.route("/api/canciones/<int:cancion_id>/playlists", methods=["POST"])
    @login_required
    def api_sync_cancion_playlists(cancion_id):
        data = request.get_json(silent=True) or {}
        playlist_ids = data.get("playlist_ids", [])

        if not isinstance(playlist_ids, list):
            return jsonify({
                "success": False,
                "message": "Formato de playlists inválido."
            }), 400

        ok = PlaylistCancion.sync_song_playlists(current_user.id, cancion_id, playlist_ids)
        if not ok:
            return jsonify({
                "success": False,
                "message": "No se pudieron actualizar las playlists."
            }), 500

        return jsonify({
            "success": True,
            "saved": len(playlist_ids) > 0
        }), 200


    @app.route("/playlist/<int:playlist_id>")
    @login_required
    def playlist_detalle(playlist_id):
        playlist = Playlist.get_by_id_and_user(playlist_id, current_user.id)
        if not playlist:
            return redirect(url_for("playlists"))

        canciones = PlaylistCancion.get_songs_by_playlist(playlist.id)
        return render_template("playlist_detalle.html", playlist=playlist, canciones=canciones)


    @app.route("/api/playlists/<int:playlist_id>/canciones/<int:cancion_id>", methods=["DELETE"])
    @login_required
    def api_quitar_cancion_playlist(playlist_id, cancion_id):
        ok = PlaylistCancion.remove_song(current_user.id, playlist_id, cancion_id)
        if not ok:
            return jsonify({
                "success": False,
                "message": "No se pudo quitar la canción de la playlist."
            }), 400

        return jsonify({"success": True}), 200


    @app.route("/api/playlists/<int:playlist_id>", methods=["DELETE"])
    @login_required
    def api_eliminar_playlist(playlist_id):
        ok = Playlist.delete(playlist_id, current_user.id)
        if not ok:
            return jsonify({
                "success": False,
                "message": "No se pudo eliminar esta playlist."
            }), 400

        return jsonify({"success": True}), 200



    return app

app = crear_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
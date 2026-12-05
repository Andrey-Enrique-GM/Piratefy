from dataclasses import dataclass
from typing import Optional, List
from persistence import get_db_connection



@dataclass
class PlaylistCancion:
    playlist_id: int
    cancion_id: int
    id: Optional[int] = None


    @classmethod
    def from_row(cls, row: dict) -> "PlaylistCancion":
        return cls(
            id=row.get("id"),
            playlist_id=row["playlist_id"],
            cancion_id=row["cancion_id"],
        )


    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "playlist_id": self.playlist_id,
            "cancion_id": self.cancion_id,
        }


    @staticmethod
    def get_saved_song_ids_by_user(usuario_id: int) -> set:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT DISTINCT pc.cancion_id
                    FROM playlist_canciones pc
                    INNER JOIN playlists p ON pc.playlist_id = p.id
                    WHERE p.usuario_id = %s
                    """,
                    (usuario_id,)
                )
                rows = cursor.fetchall()
                return {row["cancion_id"] for row in rows}
        finally:
            conn.close()


    @staticmethod
    def get_playlist_ids_for_song(usuario_id: int, cancion_id: int) -> List[int]:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT pc.playlist_id
                    FROM playlist_canciones pc
                    INNER JOIN playlists p ON pc.playlist_id = p.id
                    WHERE p.usuario_id = %s AND pc.cancion_id = %s
                    """,
                    (usuario_id, cancion_id)
                )
                rows = cursor.fetchall()
                return [row["playlist_id"] for row in rows]
        finally:
            conn.close()


    @staticmethod
    def sync_song_playlists(usuario_id: int, cancion_id: int, selected_playlist_ids: List[int]) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                # Obtener todas las playlists válidas del usuario
                cursor.execute(
                    "SELECT id FROM playlists WHERE usuario_id = %s",
                    (usuario_id,)
                )
                user_playlist_ids = {row["id"] for row in cursor.fetchall()}

                # Filtrar solo IDs que realmente pertenecen al usuario
                valid_selected = {int(pid) for pid in selected_playlist_ids if int(pid) in user_playlist_ids}

                # Eliminar de las playlists del usuario que no estén seleccionadas
                if user_playlist_ids:
                    placeholders = ",".join(["%s"] * len(user_playlist_ids))
                    cursor.execute(
                        f"DELETE FROM playlist_canciones WHERE cancion_id = %s AND playlist_id IN ({placeholders})",
                        [cancion_id, *user_playlist_ids]
                    )

                # Insertar en las playlists seleccionadas
                for pid in valid_selected:
                    cursor.execute(
                        "INSERT IGNORE INTO playlist_canciones (playlist_id, cancion_id) VALUES (%s, %s)",
                        (pid, cancion_id)
                    )

                conn.commit()
                return True
        except Exception as e:
            print(f"Error al sincronizar canción en playlists: {e}")
            return False
        finally:
            conn.close()


    @staticmethod
    def get_songs_by_playlist(playlist_id: int) -> List[dict]:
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
                    FROM playlist_canciones pc
                    INNER JOIN canciones c ON pc.cancion_id = c.id
                    INNER JOIN artistas a ON c.artista_id = a.id
                    LEFT JOIN albumes al ON c.album_id = al.id
                    WHERE pc.playlist_id = %s
                    ORDER BY pc.id ASC
                    """,
                    (playlist_id,)
                )
                return cursor.fetchall()
        finally:
            conn.close()


    @staticmethod
    def remove_song(usuario_id: int, playlist_id: int, cancion_id: int) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE pc FROM playlist_canciones pc
                    INNER JOIN playlists p ON pc.playlist_id = p.id
                    WHERE p.usuario_id = %s AND pc.playlist_id = %s AND pc.cancion_id = %s
                    """,
                    (usuario_id, playlist_id, cancion_id)
                )
                deleted = cursor.rowcount > 0
                conn.commit()
                return deleted
        except Exception as e:
            print(f"Error al quitar canción de playlist: {e}")
            return False
        finally:
            conn.close()

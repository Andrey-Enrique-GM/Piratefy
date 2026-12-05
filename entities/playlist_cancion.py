from dataclasses import dataclass
from typing import Optional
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


    @classmethod
    def get_saved_song_ids_by_user(cls, usuario_id: int) -> set[int]:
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
                    (usuario_id,),
                )
                rows = cursor.fetchall()
                return {row["cancion_id"] for row in rows}
        finally:
            conn.close()


    @classmethod
    def get_playlist_ids_for_song(cls, usuario_id: int, cancion_id: int) -> list[int]:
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
                    (usuario_id, cancion_id),
                )
                return [row["playlist_id"] for row in cursor.fetchall()]
        finally:
            conn.close()


    @classmethod
    def sync_song_playlists(cls, usuario_id: int, cancion_id: int, playlist_ids: list[int]) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                # Validar que las playlists pertenezcan al usuario
                cursor.execute(
                    "SELECT id FROM playlists WHERE usuario_id = %s",
                    (usuario_id,),
                )
                user_playlist_ids = {row["id"] for row in cursor.fetchall()}
                valid_ids = [pid for pid in playlist_ids if pid in user_playlist_ids]

                if user_playlist_ids:
                    placeholders = ", ".join(["%s"] * len(user_playlist_ids))
                    cursor.execute(
                        f"DELETE FROM playlist_canciones WHERE cancion_id = %s AND playlist_id IN ({placeholders})",
                        [cancion_id, *user_playlist_ids],
                    )

                for pid in valid_ids:
                    cursor.execute(
                        "INSERT INTO playlist_canciones (playlist_id, cancion_id) VALUES (%s, %s)",
                        (pid, cancion_id),
                    )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()


    @classmethod
    def get_songs_by_playlist(cls, playlist_id: int) -> list[dict]:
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
                    (playlist_id,),
                )
                return cursor.fetchall()
        finally:
            conn.close()


    @classmethod
    def remove_song(cls, usuario_id: int, playlist_id: int, cancion_id: int) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE pc FROM playlist_canciones pc
                    INNER JOIN playlists p ON pc.playlist_id = p.id
                    WHERE p.usuario_id = %s AND pc.playlist_id = %s AND pc.cancion_id = %s
                    """,
                    (usuario_id, playlist_id, cancion_id),
                )
                deleted = cursor.rowcount > 0
            conn.commit()
            return deleted
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

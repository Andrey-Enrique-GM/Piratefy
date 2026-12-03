from dataclasses import dataclass
from typing import Optional, List
from persistence import get_db_connection



@dataclass
class Playlist:
    nombre: str
    usuario_id: int
    id: Optional[int] = None


    @classmethod
    def from_row(cls, row: dict) -> "Playlist":
        return cls(
            id=row.get("id"),
            nombre=row["nombre"],
            usuario_id=row["usuario_id"],
        )


    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "usuario_id": self.usuario_id,
        }


    @staticmethod
    def get_by_user(usuario_id: int) -> List["Playlist"]:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, nombre, usuario_id FROM playlists WHERE usuario_id = %s ORDER BY id ASC",
                    (usuario_id,)
                )
                rows = cursor.fetchall()

                # Garantizar que exista la playlist por defecto "Tus Me Gusta"
                if not any(r["nombre"] == "Tus Me Gusta" for r in rows):
                    cursor.execute(
                        "INSERT INTO playlists (nombre, usuario_id) VALUES (%s, %s)",
                        ("Tus Me Gusta", usuario_id)
                    )
                    conn.commit()
                    cursor.execute(
                        "SELECT id, nombre, usuario_id FROM playlists WHERE usuario_id = %s ORDER BY id ASC",
                        (usuario_id,)
                    )
                    rows = cursor.fetchall()
        finally:
            conn.close()

        playlists = [Playlist.from_row(r) for r in rows]
        playlists.sort(key=lambda p: 0 if p.nombre == "Tus Me Gusta" else 1)
        return playlists


    @staticmethod
    def create(nombre: str, usuario_id: int) -> Optional["Playlist"]:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO playlists (nombre, usuario_id) VALUES (%s, %s)",
                    (nombre, usuario_id)
                )
                playlist_id = cursor.lastrowid
                conn.commit()
                return Playlist(id=playlist_id, nombre=nombre, usuario_id=usuario_id)
        except Exception as e:
            print(f"Error al crear playlist: {e}")
            return None
        finally:
            conn.close()


    @staticmethod
    def get_by_id_and_user(playlist_id: int, usuario_id: int) -> Optional["Playlist"]:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, nombre, usuario_id FROM playlists WHERE id = %s AND usuario_id = %s",
                    (playlist_id, usuario_id)
                )
                row = cursor.fetchone()
                return Playlist.from_row(row) if row else None
        finally:
            conn.close()


    @staticmethod
    def delete(playlist_id: int, usuario_id: int) -> bool:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                # Evitar borrar la playlist por defecto "Tus Me Gusta"
                cursor.execute(
                    "DELETE FROM playlists WHERE id = %s AND usuario_id = %s AND nombre <> 'Tus Me Gusta'",
                    (playlist_id, usuario_id)
                )
                deleted = cursor.rowcount > 0
                conn.commit()
                return deleted
        except Exception as e:
            print(f"Error al eliminar playlist: {e}")
            return False
        finally:
            conn.close()

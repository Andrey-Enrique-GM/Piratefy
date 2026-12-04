# Piratefy 🎶

**Piratefy** es una aplicación web para administrar y reproducir una *biblioteca musical*, desarrollada en Python con el framework **Flask** y base de datos **MySQL** bajo prácticas de **DevOps (CI/CD)**, contenerización con **Docker** y despliegue continuo en la nube.

---

## Características y módulos incluidos

- **Autenticación y gestión de usuarios:** Registro (`/signup`), inicio de sesión (`/login`) y cierre de sesión (`/logout`) con contraseñas cifradas (`Werkzeug`) y manejo de sesiones con `Flask-Login`. Al registrarse, cada usuario obtiene por defecto su playlist **"Tus Me Gusta"**.
- **Catálogo y reproductor de audio (`/inicio`):** Visualización del catálogo completo de canciones con portada, artista y álbum, reproducción de pistas en línea y opción para guardar canciones en playlists.
- **Búsqueda y descubrimiento (`/buscador`, `/buscar`, `/random`):** Búsqueda de canciones por nombre, por artista, consulta de top artistas y reproducción aleatoria.
- **Gestión de Playlists (`/playlists`, `/playlist/<id>`):** Creación de playlists personalizadas, asignación o eliminación de canciones en múltiples listas mediante la tabla intermedia `playlist_canciones` y eliminación de playlists creadas por el usuario.

---

## Arquitectura y base de datos

El esquema relacional en **MySQL** (`db/01_tablas.sql` y `db/02_datos.sql`) consta de **6 tablas**:

1. `usuarios` — Cuentas registradas de los usuarios.
2. `artistas` — Catálogo de artistas musicales.
3. `albumes` — Álbumes asociados a cada artista con su portada.
4. `canciones` — Pistas de audio vinculadas a artistas y álbumes.
5. `playlists` — Listas de reproducción pertenecientes a cada usuario.
6. `playlist_canciones` — Relación entre playlists y canciones guardadas.

---

## Prácticas DevOps, CI/CD y Deployment

- **Estrategia de Branching en GitHub:** Desarrollo colaborativo mediante ramas por funcionalidad (`feature-[description]`), ramas de pruebas unitarias e integración hacia `main` únicamente a través de **Pull Requests** revisados y aprobados.
- **Pruebas automatizadas (`pytest`):** Pruebas unitarias y de integración ubicadas en `tests/` para los módulos de usuarios, inicio de sesión, registro, artistas y búsqueda.
- **Integración Continua (GitHub Actions - `tests.yml`):** Ejecución automática de la suite de pruebas en cada `push` antes de permitir el merge hacia `main`.
- **Despliegue Continuo en la nube (GitHub Actions - `deploy.yml`):** Una vez aprobadas las pruebas y fusionado el Pull Request en `main`, el pipeline despliega automáticamente el contenedor Docker en el servidor en la nube, incluyendo gestión de rollbacks documentados en GitHub Issues y trazabilidad mediante `git revert`.

---

## Requisitos previos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y en ejecución.
- Visual Studio Code con la extensión **Dev Containers** (opcional, para desarrollar dentro del contenedor).

## Configuración e instalación con Docker

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/Andrey-Enrique-GM/Piratefy
   cd Piratefy
   ```

2. **Construir y levantar los contenedores (Aplicación + Base de datos MySQL):**
   Desde la carpeta raíz del proyecto, ejecuta:
   ```bash
   docker compose up --build
   ```
   *(O si deseas construir y ejecutar únicamente la imagen de la aplicación manualmente:)*
   ```bash
   docker build -t piratefy .
   docker run -p 5000:5000 --name piratefy-container piratefy
   ```

3. **Acceder a la aplicación:**
   Abre tu navegador en `http://localhost:5000`.

## Desarrollo con Dev Containers (VS Code)

Si utilizas la extensión **Dev Containers** en VS Code:

- Abre la carpeta del proyecto en VS Code.
- Presiona `Ctrl + Shift + P` y selecciona **Dev Containers: Reopen in Container**.
- VS Code cargará el entorno configurado en `.devcontainer/devcontainer.json` junto con los servicios definidos en `docker-compose.yml`.

## Salu2
Chihuahua!
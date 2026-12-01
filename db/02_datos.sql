SET NAMES utf8mb4;

INSERT IGNORE INTO artistas (nombre)
VALUES
    ('José José'),
    ('Luis Miguel'),
    ('Juan Gabriel'),
    ('Ado'),
    ('Michael Jackson'),
    ('B-Komachi'),
    ('OxT'),
    ('Los Vaguens'),
    ('BLACKPINK'),
    ('Jisoo'),
    ('Lana Del Rey');


INSERT IGNORE INTO albumes (nombre, artista_id, portada_url)
VALUES
    ('40 y 20', 1, '/static/covers/40y20.webp'),
    ('Romance', 2, '/static/covers/romance.webp'),
    ('Recuerdos, Vol. II', 3, '/static/covers/recuerdos2.webp'),
    ("Ado's Best Adobum", 4, '/static/covers/ados-best-adobum.webp'),
    ('Thriller', 5, '/static/covers/thriller.webp'),
    ('POP IN 2', 6, '/static/covers/pop-in-2.webp'),
    ('Overlord', 7, '/static/covers/overlord.webp'),
    ('Club De Oro', 8, '/static/covers/club-de-oro.webp'),
    ('Square Up', 9, '/static/covers/square-up.webp'),
    ('Amortage', 10, '/static/covers/amortage.webp'),
    ('Born to Die', 11, '/static/covers/born-to-die.webp'),
    ('The Great Gatsby', 11, '/static/covers/the-great-gatsby.webp');

INSERT IGNORE INTO canciones (nombre, archivo_audio, artista_id, album_id)
VALUES
    ('40 y 20', '/static/audio/40y20.mp3', 1, 1),
    ('Lo Que Quedó de Mí', '/static/audio/lo-que-quedo-de-mi.mp3', 1, 1),
    ('La Mentira', '/static/audio/la-mentira.mp3', 2, 2),
    ('Mucho Corazón', '/static/audio/mucho-corazon.mp3', 2, 2),
    ('Querida', '/static/audio/querida.mp3', 3, 3),
    ('Bésame', '/static/audio/besame.mp3', 3, 3),
    ('Usseewa', '/static/audio/usseewa.mp3', 4, 4),
    ('Aishite Aishite Aishite', '/static/audio/aishite-aishite-aishite.mp3', 4, 4),
    ('Show', '/static/audio/show.mp3', 4, 4),
    ('Odoru Ponpokorin', '/static/audio/odoru-ponpokorin.mp3', 4, 4),
    ('La Gata Bajo la Lluvia', '/static/audio/la-gata-bajo-la-lluvia.mp3', 4, 4),
    ('Thriller', '/static/audio/thriller.mp3', 5, 5),
    ('Billie Jean', '/static/audio/billie-jean.mp3', 5, 5),
    ('Beat It', '/static/audio/beat-it.mp3', 5, 5),
    ('POP IN 2', '/static/audio/pop-in-2.mp3', 6, 6),
    ('SIGN IS B', '/static/audio/sign-is-b.mp3', 6, 6),
    ('STAR☆T☆RAIN', '/static/audio/star-t-rain.mp3', 6, 6),
    ('REVENGE OF B', '/static/audio/revenge-of-b.mp3', 6, 6),
    ('GO CRY GO', '/static/audio/go-cry-go.mp3', 7, 7),
    ('CLATTANOIA', '/static/audio/clattanoia.mp3', 7, 7),
    ('Wheeler-Dealer', '/static/audio/wheeler-dealer.mp3', 7, 7),
    ('Hollow Hunger', '/static/audio/hollow-hunger.mp3', 7, 7),
    ('California', '/static/audio/california.mp3', 8, 8),
    ('Lo Que Soy', '/static/audio/lo-que-soy.mp3', 8, 8),
    ('DDU DU DDU DU', '/static/audio/ddu-du-ddu-du.mp3', 9, 9),
    ('Earthquake', '/static/audio/earthquake.mp3', 10, 10),
    ('Summertime Sadness', '/static/audio/summertime-sadness.mp3', 11, 11),
    ('Young and Beautiful', '/static/audio/young-and-beautiful.mp3', 11, 12);
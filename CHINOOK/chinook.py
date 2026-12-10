
# --- Imports ---
from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, URL, String, ForeignKey, Numeric, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


#  --- 1. CONNEXION ---

url = URL.create(
    drivername="mysql+pymysql",
    username="khalis",
    password="Chinook2026!",
    host="localhost",
    port=3306,
    database="chinook",
)

# echo=False : on n'affiche plus le SQL généré, pour lire les résultats.
# Repasse à True pour voir le SQL produit par une requête.
engine = create_engine(url, echo=False)


# --- 2. MODÈLES ---


class Base(DeclarativeBase):
    pass  # registre commun à toutes les tables


class Artist(Base):
    __tablename__ = "artists"
    artist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))  # max réel : 85 caractères


class Album(Base):
    __tablename__ = "albums"
    album_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))  # max réel : 95
    artist_id: Mapped[int] = mapped_column(ForeignKey("artists.artist_id"))


class Genre(Base):
    __tablename__ = "genres"
    genre_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))  # max réel : 18


class Playlist(Base):
    __tablename__ = "playlists"
    playlist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))  # max réel : 26


class Track(Base):
    __tablename__ = "tracks"
    track_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))  # max réel : 123
    album_id: Mapped[int] = mapped_column(ForeignKey("albums.album_id"))
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.genre_id"))
    composer: Mapped[str | None] = mapped_column(String(220))  # 978 vides → NULL autorisé
    milliseconds: Mapped[int] = mapped_column()  # durée entière en ms
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # argent → valeur exacte


class PlaylistTrack(Base):
    # Table de liaison : une playlist ↔ plusieurs morceaux, un morceau ↔ plusieurs playlists
    __tablename__ = "playlist_track"
    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.playlist_id"), primary_key=True)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"), primary_key=True)


class InvoiceLine(Base):
    __tablename__ = "invoice_line"
    invoice_line_id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int] = mapped_column()  # pas de table invoices → pas de FK
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))  # prix au moment de la vente
    quantity: Mapped[int] = mapped_column()


#  --- 3. INGESTION DES CSV ---

CSV_FOLDER = Path("/Users/khaliskodat/Desktop/IPSSI/M1")

#  tables parents avant enfants → à cause des clés étrangères
ORDRE_CHARGEMENT = [
    "artists", "albums", "genres", "tracks",
    "playlists", "playlist_track", "invoice_line",
]


def ingerer_csv(engine):
    # begin() : COMMIT automatique à la fin, ROLLBACK si erreur
    with engine.begin() as conn:
        for table in ORDRE_CHARGEMENT:
            df = pd.read_csv(CSV_FOLDER / f"{table}.csv")
            df.to_sql(table, conn, if_exists="append", index=False)
            print(f"{table} : {len(df)} lignes insérées")


def reconstruire_base(engine):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    ingerer_csv(engine)


#  --- 4. QUESTIONS ---

# session.scalars(...).all() : une seule colonne → liste de valeurs
# session.execute(...).all() : plusieurs colonnes → liste de lignes
# ession.scalar(...) : une seule valeur (un total, une moyenne)

MS_PAR_MINUTE = 60000


def q1_artistes_alphabetique(engine):
    with Session(engine) as session:
        requete = select(Artist.name).order_by(Artist.name)
        return session.scalars(requete).all()


def q2_artistes_commencant_par_a(engine):
    with Session(engine) as session:
        requete = (
            select(Artist.name)
            .where(Artist.name.like("A%"))  # % = n'importe quelle suite de caractères
            .order_by(Artist.name)
        )
        return session.scalars(requete).all()


def q3_morceaux_les_plus_longs(engine):
    with Session(engine) as session:
        minutes = func.round(Track.milliseconds / MS_PAR_MINUTE, 2)
        requete = (
            select(Track.name, minutes)
            .order_by(Track.milliseconds.desc())  # desc() = du plus grand au plus petit
            .limit(10)
        )
        return session.execute(requete).all()


def q4_morceaux_par_genre(engine):
    with Session(engine) as session:
        nb_morceaux = func.count(Track.track_id)
        requete = (
            select(Genre.name, nb_morceaux)
            .outerjoin(Track, Track.genre_id == Genre.genre_id)  # outerjoin : garde aussi un genre à 0 morceau
            .group_by(Genre.genre_id, Genre.name)
            .order_by(nb_morceaux.desc())
        )
        return session.execute(requete).all()


def q5_duree_moyenne_minutes(engine):
    with Session(engine) as session:
        requete = select(func.round(func.avg(Track.milliseconds) / MS_PAR_MINUTE, 2))
        return session.scalar(requete)


def q6_albums_de_queen(engine):
    with Session(engine) as session:
        requete = (
            select(Album.title)
            .join(Artist, Album.artist_id == Artist.artist_id)
            .where(Artist.name == "Queen")
            .order_by(Album.title)
        )
        return session.scalars(requete).all()


def q7_artistes_avec_le_plus_d_albums(engine):
    with Session(engine) as session:
        nb_albums = func.count(Album.album_id)
        requete = (
            select(Artist.name, nb_albums)
            .join(Album, Album.artist_id == Artist.artist_id)
            .group_by(Artist.artist_id, Artist.name)
            .order_by(nb_albums.desc(), Artist.name)  # à égalité : ordre alphabétique
            .limit(10)
        )
        return session.execute(requete).all()


def q8_albums_les_plus_longs(engine):
    with Session(engine) as session:
        duree_totale_ms = func.sum(Track.milliseconds)
        requete = (
            select(Album.title, func.round(duree_totale_ms / MS_PAR_MINUTE, 2))
            .join(Track, Track.album_id == Album.album_id)
            .group_by(Album.album_id, Album.title)
            .order_by(duree_totale_ms.desc())
            .limit(5)
        )
        return session.execute(requete).all()


def q9_nb_morceaux_iron_maiden(engine):
    with Session(engine) as session:
        requete = (
            select(func.count(Track.track_id))
            .join(Album, Track.album_id == Album.album_id)
            .join(Artist, Album.artist_id == Artist.artist_id)
            .where(Artist.name == "Iron Maiden")
        )
        return session.scalar(requete)


def q10_morceaux_brazilian_music(engine):
    with Session(engine) as session:
        requete = (
            select(Track.name)
            .join(PlaylistTrack, PlaylistTrack.track_id == Track.track_id)
            .join(Playlist, Playlist.playlist_id == PlaylistTrack.playlist_id)
            .where(Playlist.name == "Brazilian Music")
            .order_by(Track.name)
        )
        return session.scalars(requete).all()

# revenu d'une ligne de facture = prix unitaire × quantité
revenu = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity)


def q11_genres_les_plus_rentables(engine):
    with Session(engine) as session:
        requete = (
            select(Genre.name, revenu)
            .join(Track, Track.genre_id == Genre.genre_id)
            .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)
            .group_by(Genre.genre_id, Genre.name)
            .order_by(revenu.desc())
            .limit(5)
        )
        return session.execute(requete).all()


def q12_artistes_les_plus_rentables(engine):
    with Session(engine) as session:
        requete = (
            select(Artist.name, revenu)
            .join(Album, Album.artist_id == Artist.artist_id)
            .join(Track, Track.album_id == Album.album_id)
            .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)
            .group_by(Artist.artist_id, Artist.name)
            .order_by(revenu.desc())
            .limit(5)
        )
        return session.execute(requete).all()


#  --- 5. EXÉCUTION ---

def afficher(titre, resultat):
    print(f"\n=== {titre} ===")
    if isinstance(resultat, list):  # une liste → une ligne par élément
        for ligne in resultat:
            print(ligne)
    else:  # une valeur seule
        print(resultat)

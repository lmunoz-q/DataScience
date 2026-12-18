import re
from getpass import getpass
from pathlib import Path

import psycopg
from psycopg import sql


# Paramètres de connexion à PostgreSQL
DB_HOST = "localhost"
DB_NAME = "piscineds"
DB_USER = "lmunoz-q"

# Dossier contenant les fichiers CSV
CSV_DIR = Path("./data")


def main():
    csv_files = sorted(CSV_DIR.glob("*.csv"))

    if not csv_files:
        raise SystemExit(
            f"Aucun fichier CSV trouvé dans : {CSV_DIR.resolve()}"
        )

    # Le mot de passe est demandé sans s'afficher à l'écran.
    password = getpass(f"Mot de passe PostgreSQL pour {DB_USER} : ")

    try:
        with psycopg.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            user=DB_USER,
            password=password,
        ) as conn:

            for csv_path in csv_files:
                table_name = csv_path.stem

                if table_name.lower() == "item":
                    print(f"⏭️ {csv_path.name} ignoré")
                    continue
                # Le nom de la table vient du nom du CSV.
                # On refuse les noms contenant des caractères inattendus.
                if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
                    raise ValueError(
                        f"Nom de table non valide : {table_name!r}"
                    )

                with conn.cursor() as cur:
                    # Crée la table si elle n'existe pas encore.
                    cur.execute(
                        sql.SQL("""
                            CREATE TABLE IF NOT EXISTS {} (
                                event_time   TIMESTAMPTZ,
                                event_type   VARCHAR(40),
                                product_id   INTEGER,
                                price        NUMERIC(1000, 2),
                                user_id      BIGINT,
                                user_session UUID
                            );
                        """).format(sql.Identifier(table_name))
                    )

                    # Ouvre le CSV en Python, puis envoie son contenu
                    # au serveur PostgreSQL.
                    copy_query = sql.SQL("""
                        COPY {} FROM STDIN
                        WITH (FORMAT CSV, HEADER TRUE, DELIMITER ',')
                    """).format(sql.Identifier(table_name))

                    with csv_path.open(
                        "r",
                        encoding="utf-8",
                        newline="",
                    ) as csv_file:
                        with cur.copy(copy_query) as copy:
                            while chunk := csv_file.read(1024 * 1024):
                                copy.write(chunk)

                print(f"✅ {table_name} chargé")

    except psycopg.OperationalError as error:
        print("\nImpossible de se connecter à PostgreSQL.")
        print("Vérifie l'adresse du serveur, le nom de la base,")
        print("l'utilisateur et le mot de passe.")
        print(f"\nDétail : {error}")


if __name__ == "__main__":
    main()

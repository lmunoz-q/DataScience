import getpass

import psycopg
from psycopg import sql

DB_HOST = "localhost"
DB_NAME = "piscineds"
DB_USER = "lmunoz-q"


def main():
    password = getpass.getpass("Mot de passe PostgreSQL : ")

    with psycopg.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=password,
    ) as conn:
        with conn.cursor() as cur:
            # Cherche les tables commençant réellement par "data_"
            cur.execute("""
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = current_schema()
                  AND left(tablename, 5) = 'data_'
                ORDER BY tablename;
            """)
            tables = [row[0] for row in cur.fetchall()]

            if not tables:
                raise RuntimeError("Aucune table data_ trouvée.")

            # Assemble un SELECT par table, en protégeant les noms SQL
            selects = [
                sql.SQL("SELECT * FROM {}").format(sql.Identifier(table))
                for table in tables
            ]
            union = sql.SQL(" UNION ALL ").join(selects)

            # Attention : cette commande supprime la table customers existante.
            query = sql.SQL("""
                DROP TABLE IF EXISTS customers;
                CREATE TABLE customers AS {};
            """).format(union)

            cur.execute(query)

    print(f"✅ Table customers créée à partir de : {tables}")


if __name__ == "__main__":
    main()

import argparse, sqlite3, pandas as pd, os, re
from datetime import datetime
from kaggle.api.kaggle_api_extended import KaggleApi

def snake_case(s: str) -> str:
    s = s.strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = s.replace("-", "_")
    s = re.sub(r"\s+", "_", s)
    return s.lower()

def parse_date_added(s: str) -> str:
    if not isinstance(s, str) or not s.strip():
        return None
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(s.strip(), fmt).strftime("%Y-%m-%d")
        except Exception:
            continue
    try:
        return pd.to_datetime(s, errors="coerce").strftime("%Y-%m-%d")
    except Exception:
        return None

def split_duration(s: str):
    if not isinstance(s, str):
        return (None, None)
    s = s.strip().lower()
    parts = s.split()
    if not parts:
        return (None, None)
    try:
        val = int(parts[0])
    except Exception:
        val = None
    unit = parts[1] if len(parts) > 1 else None
    if unit is None:
        return (val, None)
    unit = "min" if "min" in unit else "season"
    return (val, unit)

def ensure_db_schema(conn: sqlite3.Connection, ddl_path: str):
    with open(ddl_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()

def to_lower_or_none(x):
    if isinstance(x, str):
        return x.strip().lower()
    return x

def download_kaggle_csv(dest_dir: str) -> str:
    os.makedirs(dest_dir, exist_ok=True)
    api = KaggleApi()
    api.authenticate()
    api.dataset_download_files("shivamb/netflix-shows", path=dest_dir, unzip=True, quiet=False)
    for name in ("netflix_titles.csv", "netflix_titles (1).csv"):
        p = os.path.join(dest_dir, name)
        if os.path.exists(p):
            return p
    for f in os.listdir(dest_dir):
        if f.lower().endswith(".csv") and "netflix" in f.lower():
            return os.path.join(dest_dir, f)
    raise FileNotFoundError("CSV do Kaggle não encontrado após download.")

def explode_multivalue(df, colname, newcol):
    tmp = df[["show_id", colname]].copy()
    tmp[colname] = tmp[colname].fillna("")
    rows = []
    for sid, raw in tmp.itertuples(index=False):
        items = [i.strip().lower() for i in str(raw).split(",") if i.strip()]
        if not items and colname == "country":
            items = ["unknown"]
        for it in items:
            rows.append((sid, it))
    return pd.DataFrame(rows, columns=["show_id", newcol]).drop_duplicates()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=False, default="./data/netflix_titles.csv",
                        help="Path to netflix_titles.csv")
    parser.add_argument("--db", default="./netflix.db", help="SQLite DB output path")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.db) if os.path.dirname(args.db) else ".", exist_ok=True)
    
    if not os.path.exists(args.input):
        print(f"[WARN] CSV não encontrado em {args.input}. Tentando baixar automaticamente do Kaggle...")
        try:
            args.input = download_kaggle_csv(os.path.join(os.path.dirname(__file__), "data"))
            print(f"[OK] CSV baixado: {args.input}")
        except Exception as e:
            print("[ERROR] Falha ao baixar do Kaggle. Configure ~/.kaggle/kaggle.json ou KAGGLE_USERNAME/KAGGLE_KEY.")
            print(f"Detalhe: {e}")
            return

    df = pd.read_csv(args.input)
    df.columns = [snake_case(c) for c in df.columns]

    df["type"] = df["type"].apply(to_lower_or_none)
    df["rating"] = df["rating"].apply(to_lower_or_none).fillna("not_rated")
    df["country"] = df["country"].apply(to_lower_or_none).fillna("unknown")
    df["date_added"] = df["date_added"].apply(parse_date_added)

    duration = df["duration"].apply(split_duration)
    df["duration_value"] = duration.apply(lambda x: x[0])
    df["duration_unit"] = duration.apply(lambda x: x[1])

    df["show_id"] = df["show_id"].astype(str)
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")
    df["duration_value"] = pd.to_numeric(df["duration_value"], errors="coerce").astype("Int64")

    con = sqlite3.connect(args.db)
    ensure_db_schema(con, os.path.join(os.path.dirname(__file__), "sql", "create_tables.sql"))
    cur = con.cursor()

    ratings = df["rating"].dropna().unique()
    cur.executemany("INSERT OR IGNORE INTO dim_rating (rating_code) VALUES (?)", [(r,) for r in ratings])
    con.commit()
    rating_map = {r: cur.execute("SELECT rating_id FROM dim_rating WHERE rating_code=?", (r,)).fetchone()[0] for r in ratings}
    
    dates = pd.to_datetime(df["date_added"], errors="coerce").dropna().unique()
    dim_date = pd.DataFrame({"full_date": pd.to_datetime(dates)})
    dim_date["date_id"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["full_date"] = dim_date["full_date"].dt.strftime("%Y-%m-%d")
    dim_date["year"] = pd.to_datetime(dim_date["full_date"]).dt.year.astype(int)
    dim_date["month"] = pd.to_datetime(dim_date["full_date"]).dt.month.astype(int)
    dim_date["quarter"] = pd.to_datetime(dim_date["full_date"]).dt.quarter.astype(int)
    cur.executemany("""
        INSERT OR IGNORE INTO dim_date (date_id, full_date, year, month, quarter)
        VALUES (?,?,?,?,?)
    """, dim_date[["date_id","full_date","year","month","quarter"]].values.tolist())
    con.commit()

    df_country = explode_multivalue(df, "country", "country_name")
    df_genre = explode_multivalue(df, "listed_in", "genre_name")
    df_cast = explode_multivalue(df, "cast", "cast_name")

    cur.executemany("INSERT OR IGNORE INTO dim_country (country_name) VALUES (?)",
                    [(c,) for c in df_country["country_name"].unique()])
    con.commit()

    cur.executemany("INSERT OR IGNORE INTO dim_genre (genre_name) VALUES (?)",
                    [(g,) for g in df_genre["genre_name"].unique()])
    con.commit()

    cur.executemany("INSERT OR IGNORE INTO dim_cast (cast_name) VALUES (?)",
                    [(c,) for c in df_cast["cast_name"].unique()])
    con.commit()

    elenco_size = df_cast.groupby("show_id").size().reset_index(name="cast_size")
    cast_size_map = dict(zip(elenco_size["show_id"], elenco_size["cast_size"]))

    fact_rows = []
    for _, row in df.iterrows():
        date_id = None
        if row["date_added"]:
            try:
                date_id = int(datetime.strptime(row["date_added"], "%Y-%m-%d").strftime("%Y%m%d"))
            except Exception:
                date_id = None

        cast_size = cast_size_map.get(row["show_id"], 0)

        release_date = None
        if pd.notnull(row["release_year"]):
            try:
                release_date = datetime(int(row["release_year"]), 1, 1).strftime("%Y-%m-%d")
            except Exception:
                release_date = None

        fact_rows.append((
            row["show_id"], row["type"], row["title"], row["director"], date_id,
            int(row["release_year"]) if pd.notnull(row["release_year"]) else None,
            release_date,
            int(row["duration_value"]) if pd.notnull(row["duration_value"]) else None,
            row["duration_unit"], row["description"], rating_map.get(row["rating"], None),
            cast_size
        ))

    cur.executemany("""
        INSERT OR REPLACE INTO fact_titles 
        (show_id, type, title, director, date_id, release_year, release_date, duration_value, duration_unit, description, rating_id, cast_size)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, fact_rows)
    con.commit()

    rows = []
    for sid, cname in df_country.itertuples(index=False):
        cid = cur.execute("SELECT country_id FROM dim_country WHERE country_name=?", (cname,)).fetchone()[0]
        rows.append((sid, cid))
    cur.executemany("INSERT OR REPLACE INTO bridge_titles_country (show_id, country_id) VALUES (?,?)", rows)
    con.commit()

    rows = []
    for sid, gname in df_genre.itertuples(index=False):
        gid = cur.execute("SELECT genre_id FROM dim_genre WHERE genre_name=?", (gname,)).fetchone()[0]
        rows.append((sid, gid))
    cur.executemany("INSERT OR REPLACE INTO bridge_titles_genre (show_id, genre_id) VALUES (?,?)", rows)
    con.commit()

    rows = []
    for sid, cname in df_cast.itertuples(index=False):
        cid = cur.execute("SELECT cast_id FROM dim_cast WHERE cast_name=?", (cname,)).fetchone()[0]
        rows.append((sid, cid))
    cur.executemany("INSERT OR REPLACE INTO bridge_titles_cast (show_id, cast_id) VALUES (?,?)", rows)
    con.commit()

    con.close()
    print("Pipeline concluído.")
    print(f"DB atualizado: {args.db}")

if __name__ == "__main__":
    main()
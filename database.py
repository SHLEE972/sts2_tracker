import csv
from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sts2_tracker.duckdb"
DATA_DIR = BASE_DIR / "data"


def connect() -> duckdb.DuckDBPyConnection:
    # 모든 Repository가 같은 DuckDB 파일을 바라보도록 연결 경로를 한 곳에서 관리한다.
    return duckdb.connect(str(DB_PATH))


def read_csv(name: str) -> list[dict[str, str]]:
    # 엑셀에서 UTF-8 BOM 형식으로 저장한 CSV도 깨지지 않도록 utf-8-sig로 읽는다.
    path = DATA_DIR / name
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def to_int(value: str | None) -> int | None:
    if value is None or value == "":
        return None
    return int(value)


def to_bool(value: str | None) -> bool | None:
    if value is None or value == "":
        return None
    return value.strip().lower() in {"true", "1", "yes", "y", "클리어"}


def create_tables(conn: duckdb.DuckDBPyConnection) -> None:
    # image_path는 이미지 파일 자체가 아니라 assets 폴더의 상대 경로를 저장한다.
    # 이렇게 저장해야 GitHub에 올린 뒤 다른 PC에서도 같은 프로젝트 구조로 실행할 수 있다.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS character(
            char_id VARCHAR(50) PRIMARY KEY,
            char_name VARCHAR(100) NOT NULL,
            base_hp INTEGER,
            image_path VARCHAR(255)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS enemy(
            enemy_id VARCHAR(50) PRIMARY KEY,
            enemy_name VARCHAR(100) NOT NULL,
            enemy_type VARCHAR(50),
            enemy_base_hp INTEGER,
            enemy_atk INTEGER,
            image_path VARCHAR(255)
        )
        """
    )
    # card는 character와 1:N 관계이므로 char_id를 외래키로 둔다.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS card(
            card_id VARCHAR(50) PRIMARY KEY,
            char_id VARCHAR(50) NOT NULL,
            card_name VARCHAR(100) NOT NULL,
            card_type VARCHAR(50),
            card_rarity VARCHAR(50),
            card_cost INTEGER,
            damage INTEGER,
            block INTEGER,
            description VARCHAR(255),
            image_path VARCHAR(255),
            FOREIGN KEY (char_id) REFERENCES character(char_id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS relic(
            relic_id VARCHAR(50) PRIMARY KEY,
            relic_name VARCHAR(100) NOT NULL,
            relic_tier VARCHAR(50),
            description VARCHAR(255),
            image_path VARCHAR(255)
        )
        """
    )
    # run_record는 한 번의 플레이 결과를 저장하고, 사용 카드/유물은 N:M 테이블로 분리한다.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS run_record(
            run_id VARCHAR(50) PRIMARY KEY,
            char_id VARCHAR(50) NOT NULL,
            enemy_id VARCHAR(50) NOT NULL,
            play_date DATE,
            is_cleared BOOLEAN,
            memo VARCHAR(255),
            FOREIGN KEY (char_id) REFERENCES character(char_id),
            FOREIGN KEY (enemy_id) REFERENCES enemy(enemy_id)
        )
        """
    )
    # 한 전적에는 여러 카드가 들어갈 수 있고, 같은 카드는 여러 전적에 재사용될 수 있다.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS run_card(
            run_id VARCHAR(50) NOT NULL,
            card_id VARCHAR(50) NOT NULL,
            PRIMARY KEY (run_id, card_id),
            FOREIGN KEY (run_id) REFERENCES run_record(run_id),
            FOREIGN KEY (card_id) REFERENCES card(card_id)
        )
        """
    )
    # 한 전적에는 여러 유물이 들어갈 수 있고, 같은 유물은 여러 전적에 재사용될 수 있다.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS run_relic(
            run_id VARCHAR(50) NOT NULL,
            relic_id VARCHAR(50) NOT NULL,
            PRIMARY KEY (run_id, relic_id),
            FOREIGN KEY (run_id) REFERENCES run_record(run_id),
            FOREIGN KEY (relic_id) REFERENCES relic(relic_id)
        )
        """
    )


def insert_csv_data(conn: duckdb.DuckDBPyConnection) -> None:
    # 사용자가 data 폴더의 CSV만 수정하면 초기화 시 DuckDB에 일괄 반영된다.
    conn.executemany(
        "INSERT INTO character VALUES (?, ?, ?, ?)",
        [
            (row["char_id"], row["char_name"], to_int(row["base_hp"]), row["image_path"])
            for row in read_csv("characters.csv")
        ],
    )
    conn.executemany(
        "INSERT INTO enemy VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                row["enemy_id"],
                row["enemy_name"],
                row["enemy_type"],
                to_int(row["enemy_base_hp"]),
                to_int(row["enemy_atk"]),
                row["image_path"],
            )
            for row in read_csv("enemies.csv")
        ],
    )
    conn.executemany(
        "INSERT INTO card VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                row["card_id"],
                row["char_id"],
                row["card_name"],
                row["card_type"],
                row["card_rarity"],
                to_int(row["card_cost"]),
                to_int(row["damage"]),
                to_int(row["block"]),
                row["description"],
                row["image_path"],
            )
            for row in read_csv("cards.csv")
        ],
    )
    conn.executemany(
        "INSERT INTO relic VALUES (?, ?, ?, ?, ?)",
        [
            (row["relic_id"], row["relic_name"], row["relic_tier"], row["description"], row["image_path"])
            for row in read_csv("relics.csv")
        ],
    )
    conn.executemany(
        "INSERT INTO run_record VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                row["run_id"],
                row["char_id"],
                row["enemy_id"],
                row["play_date"],
                to_bool(row["is_cleared"]),
                row["memo"],
            )
            for row in read_csv("run_records.csv")
        ],
    )
    conn.executemany(
        "INSERT INTO run_card VALUES (?, ?)",
        [(row["run_id"], row["card_id"]) for row in read_csv("run_cards.csv")],
    )
    conn.executemany(
        "INSERT INTO run_relic VALUES (?, ?)",
        [(row["run_id"], row["relic_id"]) for row in read_csv("run_relics.csv")],
    )


def initialize_database(reset: bool = False) -> None:
    # reset=True이면 기존 DB 파일을 삭제하고 CSV 기준으로 테이블과 데이터를 다시 만든다.
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
    with connect() as conn:
        create_tables(conn)
        has_data = conn.execute("SELECT COUNT(*) FROM character").fetchone()[0] > 0
        if reset or not has_data:
            insert_csv_data(conn)


if __name__ == "__main__":
    initialize_database(reset=True)
    print(f"Database initialized: {DB_PATH}")

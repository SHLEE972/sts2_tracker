from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

import pandas as pd

from database import connect


def _fetch_df(query: str, params: tuple = ()) -> pd.DataFrame:
    # Repository 계층은 DuckDB 조회 결과를 설계서의 인터페이스처럼 DataFrame으로 반환한다.
    with connect() as conn:
        return conn.execute(query, params).fetchdf()


def _records(df: pd.DataFrame) -> list[dict]:
    return df.to_dict("records")


def _insert_rows(table: str, columns: list[str], df: pd.DataFrame) -> None:
    # save(df) 인터페이스를 공통 처리하기 위한 삽입 헬퍼이다.
    if df.empty:
        return
    data = df.copy()
    for column in columns:
        if column not in data.columns:
            data[column] = None
    placeholders = ", ".join(["?"] * len(columns))
    values = [tuple(row[column] for column in columns) for _, row in data.iterrows()]
    with connect() as conn:
        conn.executemany(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})", values)


def _update_rows(table: str, id_column: str, columns: list[str], df: pd.DataFrame) -> None:
    # 각 도감 테이블의 update(df) 구현에서 같은 UPDATE 패턴을 재사용한다.
    if df.empty:
        return
    update_columns = [column for column in columns if column != id_column]
    assignments = ", ".join(f"{column} = ?" for column in update_columns)
    with connect() as conn:
        for _, row in df.iterrows():
            params = [row[column] if column in df.columns else None for column in update_columns]
            params.append(row[id_column])
            conn.execute(f"UPDATE {table} SET {assignments} WHERE {id_column} = ?", tuple(params))


# 아래 Interface들은 설계서 8장 Repository Interface 설계의 메서드명을 기준으로 작성했다.
class ICharacterRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """캐릭터 정보 신규 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_id(self, char_id: str) -> pd.DataFrame:
        """캐릭터 고유 ID로 단건 조회 (READ)"""
        pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """캐릭터 전체 도감 목록 조회 (READ)"""
        pass

    @abstractmethod
    def update(self, df: pd.DataFrame):
        """캐릭터 정보 수정 (UPDATE)"""
        pass

    @abstractmethod
    def delete_by_id(self, char_id: str) -> bool:
        """캐릭터 삭제 (DELETE)"""
        pass


class IEnemyRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """적 정보 신규 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_id(self, enemy_id: str) -> pd.DataFrame:
        """적 고유 ID로 단건 조회 (READ)"""
        pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """적 전체 도감 목록 조회 (READ)"""
        pass

    @abstractmethod
    def update(self, df: pd.DataFrame):
        """적 정보 수정 (UPDATE)"""
        pass

    @abstractmethod
    def delete_by_id(self, enemy_id: str) -> bool:
        """적 삭제 (DELETE)"""
        pass


class IRelicRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """유물 정보 신규 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_id(self, relic_id: str) -> pd.DataFrame:
        """유물 고유 ID로 단건 조회 (READ)"""
        pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """유물 전체 도감 목록 조회 (READ)"""
        pass

    @abstractmethod
    def update(self, df: pd.DataFrame):
        """유물 정보 수정 (UPDATE)"""
        pass

    @abstractmethod
    def delete_by_id(self, relic_id: str) -> bool:
        """유물 삭제 (DELETE)"""
        pass


class ICardRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """카드 정보 신규 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_id(self, card_id: str) -> pd.DataFrame:
        """카드 고유 ID로 단건 조회 (READ)"""
        pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """카드 전체 도감 목록 조회 (READ)"""
        pass

    @abstractmethod
    def update(self, df: pd.DataFrame):
        """카드 정보 수정 (UPDATE)"""
        pass

    @abstractmethod
    def delete_by_id(self, card_id: str) -> bool:
        """카드 삭제 (DELETE)"""
        pass


class IRunRecordRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """신규 전적 기본 정보 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_id(self, run_id: str) -> pd.DataFrame:
        """특정 전적 단건 조회 (READ)"""
        pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame:
        """전체 전적 목록 조회 (READ)"""
        pass

    @abstractmethod
    def delete_by_id(self, run_id: str) -> bool:
        """특정 전적 삭제 처리 (DELETE)"""
        pass


class IRunCardRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """전적에 사용된 카드 덱 매핑 정보 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_run_id(self, run_id: str) -> pd.DataFrame:
        """특정 전적에 사용된 카드 식별자 목록 조회 (READ)"""
        pass

    @abstractmethod
    def delete_by_run_id(self, run_id: str) -> bool:
        """특정 전적과 연관된 카드 매핑 기록 연쇄 삭제 (DELETE)"""
        pass


class IRunRelicRepository(ABC):
    @abstractmethod
    def save(self, df: pd.DataFrame):
        """전적에 획득한 유물 매핑 정보 등록 (CREATE)"""
        pass

    @abstractmethod
    def find_by_run_id(self, run_id: str) -> pd.DataFrame:
        """특정 전적에서 획득한 유물 식별자 목록 조회 (READ)"""
        pass

    @abstractmethod
    def delete_by_run_id(self, run_id: str) -> bool:
        """특정 전적과 연관된 유물 매핑 기록 연쇄 삭제 (DELETE)"""
        pass


class IRunQueryRepository(ABC):
    @abstractmethod
    def find_integrated_deck_by_run_id(self, run_id: str) -> pd.DataFrame:
        """
        RUN_RECORD, RUN_CARD, card, character 등 3개 이상의 테이블을 LEFT JOIN하여
        특정 게임 판의 전적, 선택한 캐릭터 및 상세 덱 구성을 한 번에 통합 조회 (READ)
        """
        pass


class CharacterRepository(ICharacterRepository):
    columns = ["char_id", "char_name", "base_hp", "image_path"]

    def save(self, df: pd.DataFrame):
        _insert_rows("character", self.columns, df)

    def find_by_id(self, char_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM character WHERE char_id = ?", (char_id,))

    def find_all(self) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM character ORDER BY char_id")

    def update(self, df: pd.DataFrame):
        _update_rows("character", "char_id", self.columns, df)

    def delete_by_id(self, char_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM character WHERE char_id = ?", (char_id,))
        return True


class EnemyRepository(IEnemyRepository):
    columns = ["enemy_id", "enemy_name", "enemy_type", "enemy_base_hp", "enemy_atk", "image_path"]

    def save(self, df: pd.DataFrame):
        _insert_rows("enemy", self.columns, df)

    def find_by_id(self, enemy_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM enemy WHERE enemy_id = ?", (enemy_id,))

    def find_all(self) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM enemy ORDER BY enemy_id")

    def update(self, df: pd.DataFrame):
        _update_rows("enemy", "enemy_id", self.columns, df)

    def delete_by_id(self, enemy_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM enemy WHERE enemy_id = ?", (enemy_id,))
        return True


class RelicRepository(IRelicRepository):
    columns = ["relic_id", "relic_name", "relic_tier", "description", "image_path"]

    def save(self, df: pd.DataFrame):
        _insert_rows("relic", self.columns, df)

    def find_by_id(self, relic_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM relic WHERE relic_id = ?", (relic_id,))

    def find_all(self) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM relic ORDER BY relic_id")

    def update(self, df: pd.DataFrame):
        _update_rows("relic", "relic_id", self.columns, df)

    def delete_by_id(self, relic_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM relic WHERE relic_id = ?", (relic_id,))
        return True


class CardRepository(ICardRepository):
    columns = [
        "card_id",
        "char_id",
        "card_name",
        "card_type",
        "card_rarity",
        "card_cost",
        "damage",
        "block",
        "description",
        "image_path",
    ]

    def save(self, df: pd.DataFrame):
        _insert_rows("card", self.columns, df)

    def find_by_id(self, card_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM card WHERE card_id = ?", (card_id,))

    def find_all(self) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM card ORDER BY card_id")

    def update(self, df: pd.DataFrame):
        _update_rows("card", "card_id", self.columns, df)

    def delete_by_id(self, card_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM card WHERE card_id = ?", (card_id,))
        return True


class RunRecordRepository(IRunRecordRepository):
    columns = ["run_id", "char_id", "enemy_id", "play_date", "is_cleared", "memo"]

    def save(self, df: pd.DataFrame):
        _insert_rows("run_record", self.columns, df)

    def find_by_id(self, run_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM run_record WHERE run_id = ?", (run_id,))

    def find_all(self) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM run_record ORDER BY play_date DESC, run_id DESC")

    def find_run_detail_with_items(self, run_id: str) -> pd.DataFrame:
        return RunQueryRepository().find_integrated_deck_by_run_id(run_id)

    def insert_record(self, data: dict) -> str:
        # Sequence Diagram의 insert_record(data) 흐름에 맞춘 전적 등록 진입점이다.
        return create_run(
            data["char_id"],
            data["enemy_id"],
            data["play_date"],
            bool(data.get("is_cleared")),
            data.get("card_ids", []),
            data.get("relic_ids", []),
            data.get("memo", ""),
        )

    def delete_record(self, run_id: str) -> bool:
        # 전적 삭제 시 N:M 매핑 테이블을 먼저 지우고 마지막에 run_record를 삭제한다.
        return self.delete_by_id(run_id)

    def delete_by_id(self, run_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM run_relic WHERE run_id = ?", (run_id,))
            conn.execute("DELETE FROM run_card WHERE run_id = ?", (run_id,))
            conn.execute("DELETE FROM run_record WHERE run_id = ?", (run_id,))
        return True


class RunCardRepository(IRunCardRepository):
    columns = ["run_id", "card_id"]

    def save(self, df: pd.DataFrame):
        _insert_rows("run_card", self.columns, df)

    def find_by_run_id(self, run_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM run_card WHERE run_id = ? ORDER BY card_id", (run_id,))

    def delete_by_run_id(self, run_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM run_card WHERE run_id = ?", (run_id,))
        return True


class RunRelicRepository(IRunRelicRepository):
    columns = ["run_id", "relic_id"]

    def save(self, df: pd.DataFrame):
        _insert_rows("run_relic", self.columns, df)

    def find_by_run_id(self, run_id: str) -> pd.DataFrame:
        return _fetch_df("SELECT * FROM run_relic WHERE run_id = ? ORDER BY relic_id", (run_id,))

    def delete_by_run_id(self, run_id: str) -> bool:
        with connect() as conn:
            conn.execute("DELETE FROM run_relic WHERE run_id = ?", (run_id,))
        return True


class RunQueryRepository(IRunQueryRepository):
    def find_integrated_deck_by_run_id(self, run_id: str) -> pd.DataFrame:
        # 보고서의 3개 이상 테이블 JOIN 증빙에 사용할 수 있는 통합 상세 조회 SQL이다.
        return _fetch_df(
            """
            SELECT
                rr.run_id,
                rr.play_date,
                rr.is_cleared,
                rr.memo,
                c.char_id,
                c.char_name,
                c.base_hp,
                c.image_path AS character_image,
                e.enemy_id,
                e.enemy_name,
                e.enemy_type,
                e.enemy_base_hp,
                e.enemy_atk,
                e.image_path AS enemy_image,
                ca.card_id,
                ca.card_name,
                ca.card_type,
                ca.card_rarity,
                ca.card_cost,
                ca.damage,
                ca.block,
                ca.description AS card_description,
                ca.image_path AS card_image,
                re.relic_id,
                re.relic_name,
                re.relic_tier,
                re.description AS relic_description,
                re.image_path AS relic_image
            FROM run_record rr
            LEFT JOIN character c ON rr.char_id = c.char_id
            LEFT JOIN enemy e ON rr.enemy_id = e.enemy_id
            LEFT JOIN run_card rc ON rr.run_id = rc.run_id
            LEFT JOIN card ca ON rc.card_id = ca.card_id
            LEFT JOIN run_relic rre ON rr.run_id = rre.run_id
            LEFT JOIN relic re ON rre.relic_id = re.relic_id
            WHERE rr.run_id = ?
            ORDER BY ca.card_name, re.relic_name
            """,
            (run_id,),
        )


character_repository = CharacterRepository()
enemy_repository = EnemyRepository()
relic_repository = RelicRepository()
card_repository = CardRepository()
run_record_repository = RunRecordRepository()
run_card_repository = RunCardRepository()
run_relic_repository = RunRelicRepository()
run_query_repository = RunQueryRepository()


def _repository_for_table(table: str):
    repositories = {
        "character": character_repository,
        "enemy": enemy_repository,
        "card": card_repository,
        "relic": relic_repository,
        "run_record": run_record_repository,
    }
    if table not in repositories:
        raise ValueError("지원하지 않는 테이블입니다.")
    return repositories[table]


def find_all(table: str) -> list[dict]:
    return _records(_repository_for_table(table).find_all())


def table_counts() -> list[dict]:
    return _records(
        _fetch_df(
            """
            SELECT 'character' AS table_name, COUNT(*) AS row_count FROM character
            UNION ALL SELECT 'enemy', COUNT(*) FROM enemy
            UNION ALL SELECT 'card', COUNT(*) FROM card
            UNION ALL SELECT 'relic', COUNT(*) FROM relic
            UNION ALL SELECT 'run_record', COUNT(*) FROM run_record
            UNION ALL SELECT 'run_card', COUNT(*) FROM run_card
            UNION ALL SELECT 'run_relic', COUNT(*) FROM run_relic
            ORDER BY table_name
            """
        )
    )


def image_path_samples() -> list[dict]:
    return _records(
        _fetch_df(
            """
            SELECT 'character' AS table_name, char_name AS item_name, image_path FROM character
            UNION ALL SELECT 'enemy', enemy_name, image_path FROM enemy
            UNION ALL SELECT 'card', card_name, image_path FROM card
            UNION ALL SELECT 'relic', relic_name, image_path FROM relic
            ORDER BY table_name, item_name
            LIMIT 8
            """
        )
    )


def find_run_list() -> list[dict]:
    return _records(
        _fetch_df(
            """
            SELECT
                rr.run_id,
                rr.play_date,
                rr.is_cleared,
                rr.memo,
                c.char_name,
                c.image_path AS character_image,
                e.enemy_name,
                e.enemy_type
            FROM run_record rr
            JOIN character c ON rr.char_id = c.char_id
            JOIN enemy e ON rr.enemy_id = e.enemy_id
            ORDER BY rr.play_date DESC, rr.run_id DESC
            """
        )
    )


def find_run_detail(run_id: str) -> dict:
    run = _records(
        _fetch_df(
            """
            SELECT
                rr.run_id,
                rr.play_date,
                rr.is_cleared,
                rr.memo,
                c.char_name,
                c.base_hp,
                c.image_path AS character_image,
                e.enemy_name,
                e.enemy_type,
                e.enemy_base_hp,
                e.enemy_atk,
                e.image_path AS enemy_image
            FROM run_record rr
            JOIN character c ON rr.char_id = c.char_id
            JOIN enemy e ON rr.enemy_id = e.enemy_id
            WHERE rr.run_id = ?
            """,
            (run_id,),
        )
    )
    if not run:
        return {}

    cards = _records(
        _fetch_df(
            """
            SELECT
                rc.run_id,
                ca.card_id,
                ca.card_name,
                ca.card_type,
                ca.card_rarity,
                ca.card_cost,
                ca.damage,
                ca.block,
                ca.description,
                ca.image_path
            FROM run_record rr
            LEFT JOIN run_card rc ON rr.run_id = rc.run_id
            LEFT JOIN card ca ON rc.card_id = ca.card_id
            WHERE rr.run_id = ?
            ORDER BY ca.card_name
            """,
            (run_id,),
        )
    )
    relics = _records(
        _fetch_df(
            """
            SELECT
                rr.run_id,
                re.relic_id,
                re.relic_name,
                re.relic_tier,
                re.description,
                re.image_path
            FROM run_record rr
            LEFT JOIN run_relic rr2 ON rr.run_id = rr2.run_id
            LEFT JOIN relic re ON rr2.relic_id = re.relic_id
            WHERE rr.run_id = ?
            ORDER BY re.relic_name
            """,
            (run_id,),
        )
    )
    return {"run": run[0], "cards": cards, "relics": relics}


def find_integrated_deck_by_run_id(run_id: str) -> pd.DataFrame:
    return run_query_repository.find_integrated_deck_by_run_id(run_id)


def find_integrated_join(run_id: str) -> pd.DataFrame:
    return find_integrated_deck_by_run_id(run_id)


def next_run_id() -> str:
    with connect() as conn:
        value = conn.execute(
            """
            SELECT COALESCE(MAX(CAST(SUBSTR(run_id, 4) AS INTEGER)), 0) + 1
            FROM run_record
            WHERE run_id LIKE 'RUN%'
            """
        ).fetchone()[0]
    return f"RUN{value:03d}"


def create_run(
    char_id: str,
    enemy_id: str,
    play_date: date,
    is_cleared: bool,
    card_ids: list[str],
    relic_ids: list[str],
    memo: str,
) -> str:
    # 전적 기본 정보, 사용 카드, 획득 유물을 하나의 저장 흐름으로 묶는다.
    run_id = next_run_id()
    run_record_repository.save(
        pd.DataFrame(
            [
                {
                    "run_id": run_id,
                    "char_id": char_id,
                    "enemy_id": enemy_id,
                    "play_date": play_date,
                    "is_cleared": is_cleared,
                    "memo": memo,
                }
            ]
        )
    )
    run_card_repository.save(pd.DataFrame([{"run_id": run_id, "card_id": card_id} for card_id in card_ids]))
    run_relic_repository.save(pd.DataFrame([{"run_id": run_id, "relic_id": relic_id} for relic_id in relic_ids]))
    return run_id


def delete_run(run_id: str) -> None:
    run_record_repository.delete_by_id(run_id)

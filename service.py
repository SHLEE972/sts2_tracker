from __future__ import annotations

from datetime import date

import repository as repo


def _records(df):
    # Flet 화면은 dict 목록을 다루기 편하므로 Repository의 DataFrame을 변환한다.
    return df.to_dict("records")


def _first_record(df) -> dict:
    rows = _records(df)
    return rows[0] if rows else {}


def get_catalog_list(table: str) -> list[dict]:
    # 공통 도감 화면에서 캐릭터/적/카드/유물을 같은 방식으로 조회하기 위한 함수이다.
    return repo.find_all(table)


def get_character_list() -> list[dict]:
    return _records(repo.character_repository.find_all())


def get_character_detail(char_id: str) -> dict:
    return _first_record(repo.character_repository.find_by_id(char_id))


def get_enemy_list() -> list[dict]:
    return _records(repo.enemy_repository.find_all())


def get_enemy_detail(enemy_id: str) -> dict:
    return _first_record(repo.enemy_repository.find_by_id(enemy_id))


def get_relic_list() -> list[dict]:
    return _records(repo.relic_repository.find_all())


def get_relic_detail(relic_id: str) -> dict:
    return _first_record(repo.relic_repository.find_by_id(relic_id))


def get_card_list() -> list[dict]:
    return _records(repo.card_repository.find_all())


def get_card_detail(card_id: str) -> dict:
    return _first_record(repo.card_repository.find_by_id(card_id))


def save_run_record(data: dict) -> str:
    # Controller(Flet)에서 받은 입력값을 Repository가 저장할 수 있는 형태로 정리한다.
    play_date = data.get("play_date")
    if isinstance(play_date, str):
        play_date = date.fromisoformat(play_date)
    payload = {**data, "play_date": play_date}
    return repo.run_record_repository.insert_record(payload)


def delete_run_record(run_id: str) -> bool:
    return repo.run_record_repository.delete_record(run_id)


def get_run_list() -> list[dict]:
    return repo.find_run_list()


def get_run_detail(run_id: str) -> dict:
    # 내 전적 화면의 돋보기 버튼에서 사용하는 상세 조회 서비스이다.
    return repo.find_run_detail(run_id)


def get_integrated_deck_by_run_id(run_id: str):
    # 3개 이상 테이블 JOIN 결과를 확인하거나 보고서 증빙으로 사용할 때 호출한다.
    return repo.find_integrated_deck_by_run_id(run_id)


def get_table_counts() -> list[dict]:
    return repo.table_counts()


def get_image_path_samples() -> list[dict]:
    return repo.image_path_samples()

# Slay The Spire 2 Run Tracker

2025111972 이승호 데이터베이스 Term Project 최종 구현물입니다.

## 실행 방법

```powershell
python -m pip install -r requirements.txt
python init_db.py
flet run --web --port 8550 app.py
```

## 주요 기능

- Flet 0.84.0 + DuckDB 기반 구현
- DuckDB 기반 7개 테이블 생성 및 샘플 데이터 삽입
- 캐릭터, 적, 카드, 유물 도감 조회
- 신규 플레이 전적 등록
- 전적 삭제
- RUN_RECORD, RUN_CARD, card, character, enemy, RUN_RELIC, relic을 활용한 상세 Join 분석
- DB에 저장된 이미지 경로를 Flet GUI에서 출력

## 이미지 교체

`assets` 폴더의 PNG 파일은 임시 이미지입니다. 원하는 이미지로 같은 파일명을 덮어쓰면 DB에 저장된 `assets/파일명.png` 상대경로를 유지한 채 화면 이미지가 바뀝니다.

## 데이터 수정

실제 캐릭터, 보스, 카드, 유물 데이터는 `data` 폴더의 CSV 파일에서 관리합니다.
CSV를 수정한 뒤 `python init_db.py`를 실행하면 DuckDB가 새 데이터로 다시 생성됩니다.

스키마 확장 및 기존 설계서 대비 변경사항은 `docs/schema_changes.txt`에 정리했습니다.

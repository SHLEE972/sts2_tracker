CSV 데이터 입력 안내

이 폴더의 CSV 파일을 수정한 뒤 `python init_db.py`를 실행하면 DuckDB가 새 데이터로 다시 생성됩니다.

1. characters.csv
- 캐릭터 도감 데이터
- char_id는 C001, C002처럼 고유하게 작성
- image_path는 assets/파일명.png 형태의 상대경로 사용

2. enemies.csv
- 적/보스 도감 데이터
- enemy_type에는 Boss, Elite, Monster 등을 입력

3. cards.csv
- 카드 도감 데이터
- char_id로 어느 캐릭터 카드인지 연결
- card_type 예시: Attack, Skill, Power
- card_rarity 예시: Basic, Common, Uncommon, Rare
- damage/block이 없으면 0 입력

4. relics.csv
- 유물 도감 데이터
- relic_tier 예시: Starter, Common, Uncommon, Rare, Boss, Shop

5. run_records.csv
- 플레이 전적 기본 정보
- is_cleared는 true 또는 false 입력

6. run_cards.csv
- 전적별 사용 카드 매핑
- 하나의 run_id에 여러 card_id를 여러 줄로 입력

7. run_relics.csv
- 전적별 획득 유물 매핑
- 하나의 run_id에 여러 relic_id를 여러 줄로 입력

주의:
- 설명에 쉼표(,)가 들어가면 반드시 큰따옴표로 감싸세요.
  예: "독과 단검, 드로우를 활용하는 기술형 캐릭터"
- CSV 헤더 이름은 바꾸면 안 됩니다.
- image_path에 적은 파일은 assets 폴더 안에 실제로 있어야 화면에 표시됩니다.

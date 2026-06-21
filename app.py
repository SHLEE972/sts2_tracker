from datetime import date
from pathlib import Path

import flet as ft

import service
from database import BASE_DIR, initialize_database


TABLE_LABELS = {
    "character": "캐릭터 도감",
    "enemy": "적 도감",
    "card": "카드 도감",
    "relic": "유물 도감",
}


def text(value) -> str:
    return "" if value is None else str(value)


def image_view(path: str, width: int, height: int) -> ft.Control:
    # DB에는 이미지 파일의 상대 경로만 저장하고, 화면 출력 시 실제 파일을 읽어 표시한다.
    image_path = Path(path)
    if path and not image_path.is_absolute():
        image_path = BASE_DIR / image_path
    if path and image_path.exists():
        return ft.Image(src=image_path.read_bytes(), width=width, height=height, fit=ft.BoxFit.COVER, border_radius=6)
    return ft.Container(width=width, height=height, bgcolor=ft.Colors.BLUE_GREY_100, border_radius=6)


def border() -> ft.Border:
    return ft.Border(
        left=ft.BorderSide(1, ft.Colors.BLUE_GREY_100),
        top=ft.BorderSide(1, ft.Colors.BLUE_GREY_100),
        right=ft.BorderSide(1, ft.Colors.BLUE_GREY_100),
        bottom=ft.BorderSide(1, ft.Colors.BLUE_GREY_100),
    )


def detail_row(label: str, value) -> ft.Control:
    return ft.Row(
        [
            ft.Text(label, width=92, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_700),
            ft.Text(text(value), selectable=True, expand=True),
        ],
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def section_title(label: str) -> ft.Text:
    return ft.Text(label, size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900)


def main(page: ft.Page) -> None:
    # 앱 실행 시 DB가 없으면 CSV를 기반으로 테이블과 초기 데이터를 준비한다.
    initialize_database()
    page.title = "Slay The Spire 2 플레이 기록 DB"
    page.window_width = 1180
    page.window_height = 820
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = ft.Colors.BLUE_GREY_50

    content = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)
    selected_run = ft.Ref[ft.Dropdown]()
    message = ft.Text("")

    def set_view(title: str, controls: list[ft.Control]) -> None:
        # 사이드바 메뉴를 바꿔도 전체 창은 유지하고 오른쪽 컨텐츠 영역만 교체한다.
        content.controls = [
            ft.Container(
                padding=24,
                content=ft.Column(
                    [
                        ft.Text(title, size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
                        ft.Container(height=1, bgcolor=ft.Colors.BLUE_GREY_100),
                        *controls,
                    ],
                    spacing=14,
                ),
            )
        ]
        page.update()

    def catalog_key(table: str) -> str:
        return {"character": "char_id", "enemy": "enemy_id", "card": "card_id", "relic": "relic_id"}[table]

    def catalog_name(table: str) -> str:
        return {"character": "char_name", "enemy": "enemy_name", "card": "card_name", "relic": "relic_name"}[table]

    def catalog_item(table: str, row: dict, selected_id: str) -> ft.Container:
        # 선택된 도감 항목은 흰색으로 표시해서 현재 상세 조회 대상을 구분한다.
        item_id = row[catalog_key(table)]
        selected = item_id == selected_id
        return ft.Container(
            height=62,
            padding=8,
            bgcolor=ft.Colors.WHITE if selected else ft.Colors.BLUE_GREY_50,
            border=border(),
            border_radius=6,
            on_click=lambda e, table=table, item_id=item_id: show_catalog(table, item_id),
            content=ft.Row(
                [
                    image_view(row["image_path"], 52, 42),
                    ft.Text(
                        row[catalog_name(table)],
                        size=15,
                        weight=ft.FontWeight.BOLD if selected else ft.FontWeight.NORMAL,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def catalog_detail(table: str, row: dict) -> ft.Container:
        # 테이블마다 다른 주요 컬럼을 상세 패널에 맞게 구성한다.
        if table == "character":
            title = row["char_name"]
            subtitle = f"기본 체력 {row['base_hp']}"
            details = [
                detail_row("ID", row["char_id"]),
                detail_row("기본 체력", row["base_hp"]),
                detail_row("이미지 경로", row["image_path"]),
            ]
        elif table == "enemy":
            title = row["enemy_name"]
            subtitle = f"{row['enemy_type']} / 체력 {row['enemy_base_hp']} / 공격력 {row['enemy_atk']}"
            details = [
                detail_row("ID", row["enemy_id"]),
                detail_row("종류", row["enemy_type"]),
                detail_row("체력", row["enemy_base_hp"]),
                detail_row("공격력", row["enemy_atk"]),
                detail_row("이미지 경로", row["image_path"]),
            ]
        elif table == "card":
            title = row["card_name"]
            subtitle = f"{row['card_type']} / {row['card_rarity']} / 코스트 {row['card_cost']}"
            details = [
                detail_row("ID", row["card_id"]),
                detail_row("캐릭터 ID", row["char_id"]),
                detail_row("타입", row["card_type"]),
                detail_row("희귀도", row["card_rarity"]),
                detail_row("코스트", row["card_cost"]),
                detail_row("피해", row["damage"]),
                detail_row("방어", row["block"]),
                detail_row("효과", row["description"]),
                detail_row("이미지 경로", row["image_path"]),
            ]
        else:
            title = row["relic_name"]
            subtitle = f"등급 {row['relic_tier']}"
            details = [
                detail_row("ID", row["relic_id"]),
                detail_row("등급", row["relic_tier"]),
                detail_row("효과", row["description"]),
                detail_row("이미지 경로", row["image_path"]),
            ]

        return ft.Container(
            expand=True,
            padding=18,
            border=border(),
            border_radius=6,
            bgcolor=ft.Colors.WHITE,
            content=ft.Column(
                [
                    ft.Row(
                        [
                            image_view(row["image_path"], 260, 170),
                            ft.Column(
                                [
                                    ft.Text(title, size=24, weight=ft.FontWeight.BOLD),
                                    ft.Text(subtitle, size=14, color=ft.Colors.BLUE_GREY_700),
                                ],
                                expand=True,
                            ),
                        ],
                        spacing=18,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                    ft.Container(height=1, bgcolor=ft.Colors.BLUE_GREY_100),
                    ft.Column(details, spacing=8),
                ],
                spacing=14,
                scroll=ft.ScrollMode.AUTO,
            ),
        )

    def show_catalog(table: str, selected_id: str | None = None) -> None:
        # 도감 화면은 왼쪽 목록과 오른쪽 상세 패널을 한 화면에서 함께 갱신한다.
        records = service.get_catalog_list(table)
        if not records:
            set_view(TABLE_LABELS[table], [ft.Text("등록된 데이터가 없습니다.")])
            return

        key = catalog_key(table)
        selected_id = selected_id or records[0][key]
        selected_row = next((row for row in records if row[key] == selected_id), records[0])
        list_items = [catalog_item(table, row, selected_id) for row in records]

        set_view(
            TABLE_LABELS[table],
            [
                ft.Row(
                    [
                        ft.Container(
                            width=330,
                            padding=12,
                            border=border(),
                            border_radius=6,
                            bgcolor=ft.Colors.BLUE_GREY_100,
                            content=ft.Column(list_items, spacing=8, scroll=ft.ScrollMode.AUTO),
                        ),
                        catalog_detail(table, selected_row),
                    ],
                    spacing=18,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    expand=True,
                )
            ],
        )

    def show_dashboard() -> None:
        counts = service.get_table_counts()
        count_table = ft.DataTable(
            columns=[ft.DataColumn(ft.Text("테이블")), ft.DataColumn(ft.Text("행 수"))],
            rows=[
                ft.DataRow(cells=[ft.DataCell(ft.Text(row["table_name"])), ft.DataCell(ft.Text(str(row["row_count"])))])
                for row in counts
            ],
        )
        image_table = ft.DataTable(
            columns=[ft.DataColumn(ft.Text("테이블")), ft.DataColumn(ft.Text("항목")), ft.DataColumn(ft.Text("이미지 경로"))],
            rows=[
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(row["table_name"])),
                        ft.DataCell(ft.Text(row["item_name"])),
                        ft.DataCell(ft.Text(row["image_path"])),
                    ]
                )
                for row in service.get_image_path_samples()
            ],
        )
        set_view(
            "DB 시스템 현황",
            [
                section_title("테이블 생성 및 데이터 삽입 현황"),
                ft.Row([count_table], scroll=ft.ScrollMode.AUTO),
                section_title("DB에 저장된 이미지 경로 샘플"),
                ft.Row([image_table], scroll=ft.ScrollMode.AUTO),
            ],
        )

    def run_tile(row: dict) -> ft.Control:
        result = "클리어" if row["is_cleared"] else "패배"
        return ft.Container(
            padding=12,
            border=border(),
            border_radius=6,
            bgcolor=ft.Colors.WHITE,
            content=ft.Row(
                [
                    image_view(row["character_image"], 140, 86),
                    ft.Column(
                        [
                            ft.Text(f"{row['run_id']} - {row['char_name']} vs {row['enemy_name']}", weight=ft.FontWeight.BOLD),
                            ft.Text(f"{row['play_date']} / {result} / {row['enemy_type']}"),
                            ft.Text(text(row["memo"]), size=12, color=ft.Colors.BLUE_GREY_600),
                        ],
                        expand=True,
                    ),
                    ft.IconButton(icon=ft.Icons.SEARCH, tooltip="상세 분석", on_click=lambda e, run_id=row["run_id"]: show_analysis(run_id)),
                    ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="전적 삭제", on_click=lambda e, run_id=row["run_id"]: delete_and_refresh(run_id)),
                ]
            ),
        )

    def show_runs() -> None:
        # 내 전적 화면은 저장된 전적 목록을 최신 DB 기준으로 다시 읽어 표시한다.
        records = service.get_run_list()
        set_view("내 전적", [run_tile(row) for row in records] or [ft.Text("저장된 전적이 없습니다.")])

    def delete_and_refresh(run_id: str) -> None:
        service.delete_run_record(run_id)
        show_runs()

    def show_analysis(run_id: str | None = None) -> None:
        # 돋보기 버튼을 누르면 해당 전적의 사용 카드, 획득 유물, 메모를 상세 조회한다.
        if not run_id:
            set_view("전적 상세", [ft.Text("확인할 전적이 없습니다.")])
            return
        detail = service.get_run_detail(run_id)
        if not detail:
            set_view("전적 상세", [ft.Text("전적을 찾을 수 없습니다.")])
            return
        run = detail["run"]
        result = "클리어" if run["is_cleared"] else "패배"

        card_items = [
            ft.Container(
                padding=10,
                border=border(),
                border_radius=6,
                bgcolor=ft.Colors.WHITE,
                content=ft.Row(
                    [
                        image_view(card["image_path"], 70, 48),
                        ft.Column(
                            [
                                ft.Text(card["card_name"], weight=ft.FontWeight.BOLD),
                                ft.Text(f"코스트 {card['card_cost']} / {card['description']}", size=12),
                            ],
                            expand=True,
                        ),
                    ],
                    spacing=10,
                ),
            )
            for card in detail["cards"]
            if card["card_id"]
        ]
        relic_items = [
            ft.Container(
                padding=10,
                border=border(),
                border_radius=6,
                bgcolor=ft.Colors.WHITE,
                content=ft.Row(
                    [
                        image_view(relic["image_path"], 70, 48),
                        ft.Column(
                            [
                                ft.Text(relic["relic_name"], weight=ft.FontWeight.BOLD),
                                ft.Text(relic["description"], size=12),
                            ],
                            expand=True,
                        ),
                    ],
                    spacing=10,
                ),
            )
            for relic in detail["relics"]
            if relic["relic_id"]
        ]
        set_view(
            "전적 상세",
            [
                ft.Container(
                    padding=12,
                    border=border(),
                    border_radius=6,
                    bgcolor=ft.Colors.WHITE,
                    content=ft.Row(
                        [
                            image_view(run["character_image"], 180, 110),
                            ft.Column(
                                [
                                    ft.Text(f"{run['run_id']} / {run['char_name']} / {result}", size=18, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"플레이 날짜: {run['play_date']} / 마지막 적: {run['enemy_name']}"),
                                    ft.Text(text(run["memo"]), color=ft.Colors.BLUE_GREY_600),
                                ],
                                expand=True,
                            ),
                        ]
                    ),
                ),
                section_title("사용 카드"),
                ft.Column(card_items, spacing=8),
                section_title("획득 유물"),
                ft.Column(relic_items, spacing=8),
            ],
        )

    def show_create_run() -> None:
        # 카드 목록이 많아질 수 있으므로 체크박스 대신 드롭다운과 추가 버튼으로 선택한다.
        characters = service.get_character_list()
        enemies = service.get_enemy_list()
        cards = service.get_card_list()
        relics = service.get_relic_list()
        char = ft.Dropdown(label="캐릭터", options=[ft.dropdown.Option(r["char_id"], r["char_name"]) for r in characters], width=280)
        enemy = ft.Dropdown(label="마지막 적", options=[ft.dropdown.Option(r["enemy_id"], r["enemy_name"]) for r in enemies], width=280)
        play_date = ft.TextField(label="플레이 날짜", value=str(date.today()), width=280)
        cleared = ft.Checkbox(label="클리어")
        memo = ft.TextField(label="메모", multiline=True, min_lines=2, width=580)
        card_select = ft.Dropdown(label="사용 카드", width=320)
        relic_select = ft.Dropdown(label="획득 유물", width=320, options=[ft.dropdown.Option(r["relic_id"], r["relic_name"]) for r in relics])
        selected_cards: list[str] = []
        selected_relics: list[str] = []
        selected_card_text = ft.Text("선택된 카드: 없음")
        selected_relic_text = ft.Text("선택된 유물: 없음")

        def card_name(card_id: str) -> str:
            return next((r["card_name"] for r in cards if r["card_id"] == card_id), card_id)

        def relic_name(relic_id: str) -> str:
            return next((r["relic_name"] for r in relics if r["relic_id"] == relic_id), relic_id)

        def refresh_card_options(e=None) -> None:
            # 선택한 캐릭터에 속한 카드만 전적 등록 카드 드롭다운에 보여준다.
            selected_cards.clear()
            selected_card_text.value = "선택된 카드: 없음"
            card_select.value = None
            card_select.options = [
                ft.dropdown.Option(r["card_id"], r["card_name"])
                for r in cards
                if not char.value or r["char_id"] == char.value
            ]
            page.update()

        def add_card(e) -> None:
            if card_select.value and card_select.value not in selected_cards:
                selected_cards.append(card_select.value)
                selected_card_text.value = "선택된 카드: " + ", ".join(card_name(card_id) for card_id in selected_cards)
            page.update()

        def add_relic(e) -> None:
            if relic_select.value and relic_select.value not in selected_relics:
                selected_relics.append(relic_select.value)
                selected_relic_text.value = "선택된 유물: " + ", ".join(relic_name(relic_id) for relic_id in selected_relics)
            page.update()

        char.on_change = refresh_card_options
        refresh_card_options()

        def save_run(e) -> None:
            # 필수 입력값을 확인한 뒤 Service 계층을 통해 전적과 매핑 데이터를 저장한다.
            if not char.value or not enemy.value:
                message.value = "캐릭터와 마지막 적을 선택하세요."
                message.color = ft.Colors.RED_700
                page.update()
                return
            if not selected_cards or not selected_relics:
                message.value = "카드와 유물을 각각 하나 이상 선택하세요."
                message.color = ft.Colors.RED_700
                page.update()
                return
            try:
                parsed_date = date.fromisoformat(play_date.value)
            except ValueError:
                message.value = "날짜는 YYYY-MM-DD 형식으로 입력하세요."
                message.color = ft.Colors.RED_700
                page.update()
                return
            run_id = service.save_run_record(
                {
                    "char_id": char.value,
                    "enemy_id": enemy.value,
                    "play_date": parsed_date,
                    "is_cleared": bool(cleared.value),
                    "card_ids": selected_cards,
                    "relic_ids": selected_relics,
                    "memo": memo.value,
                }
            )
            message.value = f"{run_id} 전적 저장 완료"
            message.color = ft.Colors.GREEN_700
            show_runs()

        set_view(
            "전적 등록",
            [
                ft.Row([char, enemy, play_date, cleared], wrap=True),
                section_title("사용 카드 선택"),
                ft.Row([card_select, ft.ElevatedButton("추가", icon=ft.Icons.ADD, on_click=add_card)], wrap=True),
                selected_card_text,
                section_title("획득 유물 선택"),
                ft.Row([relic_select, ft.ElevatedButton("추가", icon=ft.Icons.ADD, on_click=add_relic)], wrap=True),
                selected_relic_text,
                memo,
                ft.ElevatedButton("저장", icon=ft.Icons.SAVE, on_click=save_run),
                message,
            ],
        )

    def navigate(index: int) -> None:
        if index == 0:
            show_catalog("character")
        elif index == 1:
            show_catalog("enemy")
        elif index == 2:
            show_catalog("relic")
        elif index == 3:
            show_catalog("card")
        elif index == 4:
            show_create_run()
        elif index == 5:
            show_runs()

    rail = ft.NavigationRail(
        selected_index=0,
        min_width=92,
        label_type=ft.NavigationRailLabelType.ALL,
        destinations=[
            ft.NavigationRailDestination(icon=ft.Icons.PERSON, label="캐릭터 도감"),
            ft.NavigationRailDestination(icon=ft.Icons.SHIELD, label="적 도감"),
            ft.NavigationRailDestination(icon=ft.Icons.AUTO_AWESOME, label="유물 도감"),
            ft.NavigationRailDestination(icon=ft.Icons.STYLE, label="카드 도감"),
            ft.NavigationRailDestination(icon=ft.Icons.ADD_CIRCLE_OUTLINE, label="전적 등록"),
            ft.NavigationRailDestination(icon=ft.Icons.LIST_ALT, label="내 전적"),
        ],
        on_change=lambda e: navigate(e.control.selected_index),
        bgcolor=ft.Colors.WHITE,
    )
    page.add(ft.Row([rail, ft.VerticalDivider(width=1), content], expand=True))
    show_catalog("character")


if __name__ == "__main__":
    ft.app(target=main)

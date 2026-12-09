"""気象庁の API を使った天気予報アプリ（DS Programming II 個人課題2）。

左の一覧で地域を選ぶと、その地域の週間予報をカードで表示する。
API の取得と JSON の読み取りは jma.py にある。
"""

from datetime import date, datetime

import flet as ft
import requests

import jma

WEEKDAYS = "月火水木金土日"

SIDEBAR_BG = ft.Colors.BLUE_GREY_700
CONTENT_BG = ft.Colors.BLUE_GREY_50
HEADER_BG = ft.Colors.INDIGO_900


def format_day(iso_date: str) -> str:
    """"2026-12-09" → "12/9（水）"。"""
    d = date.fromisoformat(iso_date)
    return f"{d.month}/{d.day}（{WEEKDAYS[d.weekday()]}）"


def format_report_time(iso_datetime: str) -> str:
    """"2026-12-09T05:00:00+09:00" → "12月9日 5時 発表"。"""
    t = datetime.fromisoformat(iso_datetime)
    return f"{t.month}月{t.day}日 {t.hour}時 発表"


def temp_text(value: str) -> str:
    return f"{value}℃" if value else "--"


# ---------------------------------------------------------------------------
# 部品
# ---------------------------------------------------------------------------


def day_card(day: jma.DailyForecast, is_today: bool) -> ft.Container:
    """1日分の予報カード。"""
    return ft.Container(
        col={"xs": 6, "sm": 4, "md": 3},
        bgcolor=ft.Colors.WHITE,
        border_radius=10,
        border=ft.Border.all(2, ft.Colors.INDIGO_300) if is_today else None,
        padding=ft.Padding.symmetric(vertical=14, horizontal=8),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Text(
                    ("今日 " if is_today else "") + format_day(day.date),
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.BLUE_GREY_800,
                ),
                ft.Text(day.icon, size=34),
                ft.Text(day.weather, size=13, color=ft.Colors.BLUE_GREY_900),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=4,
                    controls=[
                        ft.Text(temp_text(day.temp_min), color=ft.Colors.BLUE_600, size=14),
                        ft.Text("/", color=ft.Colors.BLUE_GREY_400, size=14),
                        ft.Text(temp_text(day.temp_max), color=ft.Colors.RED_600, size=14),
                    ],
                ),
                ft.Text(
                    f"降水確率 {day.pop}%" if day.pop else "降水確率 --",
                    size=11,
                    color=ft.Colors.BLUE_GREY_500,
                ),
            ],
        ),
    )


def area_section(area: jma.AreaForecast) -> ft.Column:
    """1つの地域（例: 東京地方）の見出しと7日分のカード。"""
    today = date.today().isoformat()
    caption = f"{area.name}（気温: {area.station}）" if area.station else area.name
    return ft.Column(
        spacing=10,
        controls=[
            ft.Text(caption, size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[day_card(d, d.date == today) for d in area.days],
            ),
        ],
    )


# ---------------------------------------------------------------------------
# 画面
# ---------------------------------------------------------------------------


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.padding = 0
    page.window.width = 1100
    page.window.height = 760
    page.theme_mode = ft.ThemeMode.LIGHT

    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY_OUTLINED, color=ft.Colors.AMBER_300),
        title=ft.Text("天気予報", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
        bgcolor=HEADER_BG,
    )

    # 右側（予報の表示エリア）
    content = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=24)

    def show_message(text: str, icon=ft.Icons.INFO_OUTLINE):
        content.controls = [
            ft.Container(
                padding=40,
                content=ft.Row(
                    controls=[
                        ft.Icon(icon, color=ft.Colors.BLUE_GREY_400),
                        ft.Text(text, color=ft.Colors.BLUE_GREY_600, size=15),
                    ]
                ),
            )
        ]

    # 左側（地域リスト）
    sidebar_list = ft.ListView(expand=True, spacing=0)
    office_tiles: list[ft.ListTile] = []

    def select_office(e: ft.Event[ft.ListTile]):
        office: jma.Office = e.control.data
        for tile in office_tiles:
            tile.selected = tile is e.control

        content.controls = [ft.Row([ft.ProgressRing(width=24, height=24), ft.Text("読み込み中…")])]
        page.update()

        try:
            forecast = jma.fetch_forecast(office.code)
        except (requests.RequestException, ValueError, KeyError, IndexError) as err:
            show_message(f"{office.name}の天気予報を取得できませんでした（{err.__class__.__name__}）", ft.Icons.ERROR_OUTLINE)
            page.update()
            return

        content.controls = [
            ft.Column(
                spacing=2,
                controls=[
                    ft.Text(f"{office.name}の天気予報", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
                    ft.Text(
                        f"{forecast.office_name} {format_report_time(forecast.report_datetime)}（地域コード {office.code}）",
                        size=12,
                        color=ft.Colors.BLUE_GREY_500,
                    ),
                ],
            ),
            *[area_section(a) for a in forecast.areas],
        ]
        page.update()

    def build_sidebar():
        try:
            regions = jma.fetch_regions()
        except (requests.RequestException, ValueError, KeyError) as err:
            show_message(f"地域リストを取得できませんでした（{err.__class__.__name__}）", ft.Icons.ERROR_OUTLINE)
            return

        for region in regions:
            tiles = []
            for office in region.offices:
                tile = ft.ListTile(
                    title=ft.Text(office.name, size=14),
                    subtitle=ft.Text(office.code, size=11),
                    dense=True,
                    data=office,
                    on_click=select_office,
                    text_color=ft.Colors.WHITE,
                    selected_color=ft.Colors.AMBER_200,
                    selected_tile_color=ft.Colors.BLUE_GREY_800,
                    content_padding=ft.Padding.only(left=28, right=12),
                )
                tiles.append(tile)
            office_tiles.extend(tiles)
            sidebar_list.controls.append(
                ft.ExpansionTile(
                    title=ft.Text(region.name, size=14, weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(region.code, size=11),
                    controls=tiles,
                    text_color=ft.Colors.WHITE,
                    collapsed_text_color=ft.Colors.WHITE,
                    icon_color=ft.Colors.AMBER_200,
                    collapsed_icon_color=ft.Colors.BLUE_GREY_100,
                )
            )
        show_message("左の一覧から地域を選んでください")

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    width=260,
                    bgcolor=SIDEBAR_BG,
                    padding=ft.Padding.only(top=8),
                    content=ft.Column(
                        spacing=0,
                        controls=[
                            ft.Container(
                                padding=ft.Padding.symmetric(horizontal=16, vertical=8),
                                content=ft.Text("地域を選択", color=ft.Colors.BLUE_GREY_100, size=12),
                            ),
                            sidebar_list,
                        ],
                        expand=True,
                    ),
                ),
                ft.Container(
                    expand=True,
                    bgcolor=CONTENT_BG,
                    padding=24,
                    content=content,
                ),
            ],
        )
    )

    build_sidebar()
    page.update()


if __name__ == "__main__":
    ft.run(main)

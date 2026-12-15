"""気象庁 API の JSON の読み取りのテスト（通信せず、保存した JSON で確かめる）。

実行: このフォルダ（lesson3/weather）で `uv run pytest`
tests/data の JSON は 2026-12-09 05時発表の実データ（area.json は centers と offices だけに縮めた）。
"""

import json
from pathlib import Path

import jma

DATA = Path(__file__).parent / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_parse_regions():
    regions = jma.parse_regions(load("area.json"))
    assert len(regions) == 11
    kanto = next(r for r in regions if r.code == "010300")
    assert kanto.name == "関東甲信地方"
    tokyo = next(o for o in kanto.offices if o.code == "130000")
    assert tokyo.name == "東京都"
    assert sum(len(r.offices) for r in regions) == 58


def test_weather_name_and_icon():
    assert jma.weather_name("101") == "晴時々曇"
    assert jma.weather_icon("101") == "☀️☁️"
    assert jma.weather_icon("313") == "☔☁️"
    assert jma.weather_icon("200") == "☁️"
    assert jma.weather_icon("308") == "☔🌀"
    # 表に無いコードは大まかな天気にする
    assert jma.weather_name("199") == "晴"
    assert jma.weather_name("999") == "不明"


def test_parse_forecast_tokyo():
    forecast = jma.parse_forecast(load("forecast_130000.json"))
    assert forecast.office_name == "気象庁"
    assert [a.name for a in forecast.areas] == ["東京地方", "伊豆諸島北部", "伊豆諸島南部", "小笠原諸島"]
    tokyo = forecast.areas[0]
    assert tokyo.station == "東京"
    assert len(tokyo.days) == 7
    day2 = tokyo.days[1]
    assert (day2.date, day2.weather, day2.pop, day2.temp_min, day2.temp_max) == (
        "2026-12-10", "曇時々雨", "80", "7", "10"
    )


def test_today_is_filled_from_short_term_forecast():
    # 週間予報では今日の降水確率・気温が空欄なので、今日・明日の予報から補う
    today = jma.parse_forecast(load("forecast_130000.json")).areas[0].days[0]
    assert today.date == "2026-12-09"
    assert today.pop == "60"  # 今日の時間帯（60, 60, 50）の最大
    assert today.temp_max == "12"  # 東京の 9時の値
    assert today.temp_min == ""  # 朝の最低気温は発表済みで、空欄のまま


def test_area_without_own_forecast_file():
    # 奄美地方（460040）は鹿児島県（460100）の予報に含まれる
    assert jma.FORECAST_CODE_ALIASES["460040"] == "460100"
    forecast = jma.parse_forecast(load("forecast_460100.json"))
    assert len(forecast.areas) == 2
    amami = jma.only_area(forecast, "460040")
    assert [a.name for a in amami.areas] == ["奄美地方"]
    assert amami.areas[0].station == "名瀬"


def test_only_area_keeps_all_when_no_match():
    forecast = jma.parse_forecast(load("forecast_130000.json"))
    assert len(jma.only_area(forecast, "130000").areas) == 4

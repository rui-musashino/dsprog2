"""気象庁 API からデータを取り、画面で使いやすい形に整える。

画面（main.py）から切り離してあるので、保存した JSON でテストできる。
"""

from dataclasses import dataclass, field
from datetime import datetime

import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"

# 予報ファイルが無い地域は、まとめて発表している気象台の予報を使う
#   014030 十勝地方 → 014100 釧路・根室・十勝地方
#   460040 奄美地方 → 460100 鹿児島県
FORECAST_CODE_ALIASES = {"014030": "014100", "460040": "460100"}

TIMEOUT = 10  # 秒


# ---------------------------------------------------------------------------
# データの形
# ---------------------------------------------------------------------------


@dataclass
class Office:
    """府県予報区（例: 東京都 130000）。天気予報はこの単位で取得する。"""

    code: str
    name: str


@dataclass
class Region:
    """地方（例: 関東甲信地方 010300）。サイドバーの見出しになる。"""

    code: str
    name: str
    offices: list[Office] = field(default_factory=list)


@dataclass
class DailyForecast:
    date: str  # "2026-12-09"
    weather_code: str
    weather: str  # "晴時々曇"
    icon: str  # 絵文字
    pop: str  # 降水確率（%）。分からなければ ""
    temp_min: str  # 最低気温（℃）。分からなければ ""
    temp_max: str  # 最高気温（℃）。分からなければ ""


@dataclass
class AreaForecast:
    """1つの地域（例: 東京地方）の週間予報。"""

    code: str  # "130010"
    name: str  # "東京地方"
    station: str  # 気温の観測地点（例: "東京"）
    days: list[DailyForecast]


@dataclass
class Forecast:
    office_name: str  # 発表した気象台
    report_datetime: str
    areas: list[AreaForecast]


# ---------------------------------------------------------------------------
# 天気コード → 文字と絵文字
# ---------------------------------------------------------------------------

SUN, CLOUD, RAIN, SNOW, STORM = "☀️", "☁️", "☔", "❄️", "🌀"

# よく出るコードの表記（気象庁の天気予報ページの表記に合わせた）
WEATHER_NAMES = {
    "100": "晴", "101": "晴時々曇", "102": "晴一時雨", "103": "晴時々雨",
    "104": "晴一時雪", "105": "晴時々雪", "110": "晴後時々曇", "111": "晴後曇",
    "112": "晴後一時雨", "113": "晴後時々雨", "114": "晴後雨", "115": "晴後一時雪",
    "116": "晴後時々雪", "117": "晴後雪",
    "200": "曇", "201": "曇時々晴", "202": "曇一時雨", "203": "曇時々雨",
    "204": "曇一時雪", "205": "曇時々雪", "206": "曇一時雨か雪", "207": "曇時々雨か雪",
    "209": "霧", "210": "曇後時々晴", "211": "曇後晴", "212": "曇後一時雨",
    "213": "曇後時々雨", "214": "曇後雨", "215": "曇後一時雪", "216": "曇後時々雪",
    "217": "曇後雪", "218": "曇後雨か雪",
    "300": "雨", "301": "雨時々晴", "302": "雨時々止む", "303": "雨時々雪",
    "304": "雨か雪", "306": "大雨", "308": "暴風雨", "309": "雨一時雪",
    "311": "雨後晴", "313": "雨後曇", "314": "雨後時々雪", "315": "雨後雪",
    "400": "雪", "401": "雪時々晴", "402": "雪時々止む", "403": "雪時々雨",
    "405": "大雪", "406": "風雪強い", "407": "暴風雪", "409": "雪一時雨",
    "411": "雪後晴", "413": "雪後曇", "414": "雪後雨",
}

_MAIN_BY_FIRST_DIGIT = {"1": (SUN, "晴"), "2": (CLOUD, "曇"), "3": (RAIN, "雨"), "4": (SNOW, "雪")}


def weather_name(code: str) -> str:
    """天気コードを「晴時々曇」のような文字にする。表に無ければ大まかな天気を返す。"""
    if code in WEATHER_NAMES:
        return WEATHER_NAMES[code]
    main = _MAIN_BY_FIRST_DIGIT.get(code[:1])
    return main[1] if main else "不明"


def weather_icon(code: str) -> str:
    """天気コードを絵文字にする（例: 102 晴一時雨 → ☀️☔）。"""
    main = _MAIN_BY_FIRST_DIGIT.get(code[:1])
    if main is None:
        return "❓"
    name = weather_name(code)
    if "暴風" in name:
        return main[0] + STORM
    # 2つ目の天気（「時々曇」「後雨」など）を探して絵文字を足す
    rest = name[1:]
    for word, icon in (("晴", SUN), ("曇", CLOUD), ("雨", RAIN), ("雪", SNOW)):
        if word in rest and icon != main[0]:
            return main[0] + icon
    return main[0]


# ---------------------------------------------------------------------------
# API の取得
# ---------------------------------------------------------------------------


def fetch_json(url: str):
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def fetch_regions() -> list[Region]:
    """地域リスト（地方とその中の府県予報区）を取得する。"""
    return parse_regions(fetch_json(AREA_URL))


def fetch_forecast(office_code: str) -> Forecast:
    """府県予報区のコードから週間予報を取得する。"""
    code = FORECAST_CODE_ALIASES.get(office_code, office_code)
    forecast = parse_forecast(fetch_json(FORECAST_URL.format(code=code)))
    return only_area(forecast, office_code)


def only_area(forecast: Forecast, office_code: str) -> Forecast:
    """まとめて発表された予報に、選んだ地域そのものがあれば、その地域だけにする（例: 奄美地方）。"""
    matched = [a for a in forecast.areas if a.code == office_code]
    if matched:
        forecast.areas = matched
    return forecast


# ---------------------------------------------------------------------------
# JSON の読み取り
# ---------------------------------------------------------------------------


def parse_regions(area_json: dict) -> list[Region]:
    """area.json の centers（地方）と offices（府県予報区）を、地方ごとにまとめる。"""
    offices = area_json["offices"]
    regions = []
    for center_code, center in area_json["centers"].items():
        region = Region(code=center_code, name=center["name"])
        for office_code in center["children"]:
            if office_code in offices:
                region.offices.append(Office(code=office_code, name=offices[office_code]["name"]))
        regions.append(region)
    return regions


def _date(time_define: str) -> str:
    return datetime.fromisoformat(time_define).date().isoformat()


def _find_area(areas: list, code: str, fallback_first: bool):
    for area in areas:
        if area["area"]["code"] == code:
            return area
    return areas[0] if fallback_first and areas else None


def _today_from_short_term(short_term: dict, area_code: str, station_code: str, date: str) -> dict:
    """今日の分は週間予報では空欄が多いので、今日・明日の予報（1つ目のブロック）から補う。

    週間予報の地域（例: 福岡県）が今日・明日の予報の地域（福岡地方・北九州地方…）と
    一致しないときは、先頭の地域（県庁所在地を含む地域）の値を使う。
    """
    found = {}
    series = short_term["timeSeries"]

    # 降水確率: 今日の時間帯のうち一番高い値
    if len(series) > 1:
        pop_area = _find_area(series[1]["areas"], area_code, fallback_first=True)
        pops = [
            int(p)
            for t, p in zip(series[1]["timeDefines"], pop_area.get("pops", []))
            if _date(t) == date and p != ""
        ]
        if pops:
            found["pop"] = str(max(pops))

    # 気温: 同じ観測地点の、今日 9時の値が日中の最高気温
    if len(series) > 2:
        temp_area = _find_area(series[2]["areas"], station_code, fallback_first=False)
        if temp_area:
            for t, temp in zip(series[2]["timeDefines"], temp_area.get("temps", [])):
                if _date(t) == date and datetime.fromisoformat(t).hour == 9 and temp != "":
                    found["temp_max"] = temp
    return found


def parse_forecast(forecast_json: list) -> Forecast:
    """forecast/{code}.json の週間予報（2つ目のブロック）を、地域ごと・日ごとに整える。"""
    short_term, weekly = forecast_json[0], forecast_json[1]
    weather_ts, temp_ts = weekly["timeSeries"][0], weekly["timeSeries"][1]
    dates = [_date(t) for t in weather_ts["timeDefines"]]

    areas = []
    for i, area in enumerate(weather_ts["areas"]):
        temps = temp_ts["areas"][i] if i < len(temp_ts["areas"]) else {}
        days = []
        for d, date in enumerate(dates):
            code = area["weatherCodes"][d]
            day = DailyForecast(
                date=date,
                weather_code=code,
                weather=weather_name(code),
                icon=weather_icon(code),
                pop=area.get("pops", [""] * len(dates))[d],
                temp_min=temps.get("tempsMin", [""] * len(dates))[d],
                temp_max=temps.get("tempsMax", [""] * len(dates))[d],
            )
            if d == 0:
                station_code = temps.get("area", {}).get("code", "")
                today = _today_from_short_term(short_term, area["area"]["code"], station_code, date)
                for key, value in today.items():
                    if getattr(day, key) == "":
                        setattr(day, key, value)
            days.append(day)
        areas.append(
            AreaForecast(
                code=area["area"]["code"],
                name=area["area"]["name"],
                station=temps.get("area", {}).get("name", ""),
                days=days,
            )
        )

    return Forecast(
        office_name=short_term["publishingOffice"],
        report_datetime=short_term["reportDatetime"],
        areas=areas,
    )

# 天気予報アプリ（DS Programming II 個人課題2）

気象庁の API を使った天気予報アプリです。Flet で作っています。

![東京都の週間予報](screenshots/01_tokyo.jpg)

## できること

- 起動すると、気象庁の API から地域リスト（地方と府県予報区のコード）を取得し、左の一覧に表示する
  - `http://www.jma.go.jp/bosai/common/const/area.json`
  - 地方を `ExpansionTile`、その中の府県予報区を `ListTile` で表示（名前とコード）
- 地域を選ぶと、その地域の天気予報を取得し、7日分をカードで表示する
  - `https://www.jma.go.jp/bosai/forecast/data/forecast/{地域コード}.json`
  - カードは `ResponsiveRow` で並べ、画面の幅に合わせて列の数が変わる
  - 日付・天気（絵文字と文字）・最低／最高気温・降水確率
  - 今日の分は週間予報では空欄が多いので、今日・明日の予報から降水確率と最高気温を補う
- 予報ファイルの無い十勝地方（014030）と奄美地方（460040）は、まとめて発表している気象台の予報を使う
- 通信できないときは、画面にエラーを表示する

## ファイル

- `src/main.py`: 画面（Flet）
- `src/jma.py`: API の取得（`requests`）と JSON の読み取り
- `tests/test_jma.py`: JSON の読み取りのテスト（保存した実データを使い、通信しない）

## 実行

```bash
cd lesson3/weather
uv run flet run src/main.py          # デスクトップ
uv run flet run --web src/main.py    # ブラウザ
uv run pytest                         # テスト
```

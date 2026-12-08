# 科学電卓（DS Programming II 個人課題1）

Flet のデモの電卓を改良し、科学計算モードを付けた。

## 追加した機能

- 画面上のスイッチで「科学計算モード」を切り替える
- 科学計算のボタン（13個）: `sin` `cos` `tan`（角度は度）、`log`（常用対数）、`ln`（自然対数）、`eˣ`、`√`、`x²`、`xʸ`、`1/x`、`x!`、`π`、`e`
- 途中の式（例: `2 xʸ 10 =`、`sin(30)`）を結果の上に小さく表示
- 定義域の外（`log 0`、`tan 90°`、`√-4`、0 での割り算など）は `Error` を表示
- 使いやすさの工夫: ウィンドウのタイトルを「科学電卓」に、科学計算ボタンは青緑にして数字・四則演算と区別

## 動かしたところ

| 2 の 10 乗 | sin 30° |
|---|---|
| ![2のxʸ 10 = 1024](screenshots/01_power_2_10.png) | ![sin(30) = 0.5](screenshots/02_sin30.png) |

## テスト

```bash
uv run pytest
```

計算ロジック（四則演算・累乗・三角関数・対数・定義域のエラー）を確かめる。

---

## Clac app（Flet テンプレートの説明）

## Run the app

### uv

Run as a desktop app:

```bash
uv run flet run
```

Run as a web app:

```bash
uv run flet run --web
```

For more details on running the app, refer to the [Getting Started Guide](https://flet.dev/docs/).

## Build the app

### Android

```bash
flet build apk -v
```

For more details on building and signing `.apk` or `.aab`, refer to the [Android Packaging Guide](https://flet.dev/docs/publish/android/).

### iOS

```bash
flet build ipa -v
```

For more details on building and signing `.ipa`, refer to the [iOS Packaging Guide](https://flet.dev/docs/publish/ios/).

### macOS

```bash
flet build macos -v
```

For more details on building macOS package, refer to the [macOS Packaging Guide](https://flet.dev/docs/publish/macos/).

### Linux

```bash
flet build linux -v
```

For more details on building Linux package, refer to the [Linux Packaging Guide](https://flet.dev/docs/publish/linux/).

### Windows

```bash
flet build windows -v
```

For more details on building Windows package, refer to the [Windows Packaging Guide](https://flet.dev/docs/publish/windows/).

### Web

```bash
flet build web -v
```

For more details on building Web app, refer to the [Web Packaging Guide](https://flet.dev/docs/publish/web/).

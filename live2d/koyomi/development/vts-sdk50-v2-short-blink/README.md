# 小坂こよみ VTube Studio用開発版 v2

[設定付きZIP](https://github.com/tyamada/koyomi-live2d/raw/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v2-short-blink/koyomi-vts-v2-short-blink.zip)をv1とは別のフォルダーに展開し、`koyomi-vts-v2-short-blink` フォルダーを VTube Studioの `Live2DModels` に入れて選びます。ZIPにはCubism SDK 5.0の実行データ、表情・モーションと設定を同梱しています。

[v38](../../README.md)を基に書き出したVTube Studio向け開発版v1を基準に、左右の開眼パラメータ `EyeOpenLeft → ParamEyeLOpen` と `EyeOpenRight → ParamEyeROpen` のVTube Studio側の平滑化を10から0にしました。入力と出力の範囲は各0〜1です。モデル、テクスチャ、6表情、物理設定、自己紹介の口パク曲線はv1と同一です。

Steam版VTube Studio 1.35.10で、同じ1470 × 922の画角で顔X 0°・−8°・+8°、両目・左目・右目に130 msと250 msの閉眼入力を送りました。130 msの9条件で、閉じる側の出力はv1の約0.065からv2の0.000になり、録画でも白目と虹彩の細い筋が消えました。片目閉じでは反対側の出力が1.000を保ちました。[API出力CSV](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/vts-sdk50-v2-short-blink/blink-api-comparison.csv)

採用音声Iの同条件での対照録画では、口が音声より後に動いた推定差は、冒頭・中盤・終盤の順にv1が36・32・32 ms、v2が36・32・28 msでした。両者の差は最大4 msで、録画1フレーム未満です。自己紹介の口パク曲線と音声ファイルを引き継ぎ、録画後の時間補正はしていません。[測定結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/vts-sdk50-v2-short-blink/verification.json)

VTube Studioでは実際のカメラ映像の代わりに公式APIから入力を送りました。カメラ入力を使ったときの開眼の揺れと、まばたきの見え方は未測定です。

[利用条件](LICENSE.md)。録画の音声は **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** で、CC BY 4.0の対象外です。

## 移行先のファイル照合

[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v2-short-blink/README.md)のうち、下記の1件を確認します。[ルートの SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を作業フォルダー直下に保存し、対象ファイルは `development/vts-sdk50-v2-short-blink/` 以下の階層を保って配置してください。固定版全体を取得した場合は、そのルートで実行できます。

Python 3 を使い、照合表自体と各ファイルの SHA-256 を確認します。`OK` が1件表示されれば一致です。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

folder = Path("development/vts-sdk50-v2-short-blink")
files = '''koyomi-vts-v2-short-blink.zip'''.splitlines()
checks = Path("SHA256SUMS").read_bytes()
if sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の SHA256SUMS を使用してください")
expected = {line[66:]: line[:64] for line in checks.decode().splitlines()}
for name in files:
    path = folder / name
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected.get(str(path)):
        raise SystemExit(f"ファイルがないか、内容が一致しません　{path}")
    print("OK", path)
PY
```

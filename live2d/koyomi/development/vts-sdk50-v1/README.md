# 小坂こよみ VTube Studio用開発版 v1

[設定付きZIP](https://github.com/tyamada/koyomi-live2d/raw/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/koyomi-vts-v1-sdk50-configured.zip) · [書き出し時のZIP](https://github.com/tyamada/koyomi-live2d/raw/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/koyomi-vts-v1-sdk50.zip) · [復元と起動](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/VTube-Studio.md) · 編集原本 `koyomi-vts-v1.cmo3`（手元で保管）

実行用ファイルは上記のZIPから復元してください。通常版と設定付き版では表情04〜06の内容が異なるため、別々のフォルダーに展開します。

- Cubism Viewerでは書き出し時のZIPを展開し、`koyomi-vts-v1/koyomi-vts-v1.model3.json` を開きます。
- VTube Studioでは設定付きZIPを展開し、`koyomi-vts-v1-configured` フォルダーごと配置します。[導入手順と割り当て表](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/VTube-Studio.md)を参照してください。

[通常配布のv38](../../README.md)（`5577dae6bc6a0cc2b23035e8aa1618eac20c95e6`）を基準に、Cubism Editor 5.3.05の書き出し設定で **SDK 5.0 / Cubism 5.0対応**を選びました。制作時のmain `f7889fe71637c38be2bb60c936b1781bf2b2f6a6` と制作履歴を確認し、顔向き・まばたき・口パク・6表情・髪揺れ・採用音声Iがまとまって検証済みのv38を選定しました。v53の大きな横向きとv66以降の全身モデルは個別の開発版です。v38の通常配布と編集原本を保持しています。

[同じ画角・採用音声Iの比較動画](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/preview/koyomi-v38-vts-comparison.mp4) · [設定付き版の6表情と斜め向きの確認画像](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/preview/expressions-configured.jpg) · [検証結果](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification.json)

- 比較動画は左v38、右VTube Studio用v1。Cubism Coreで、同じ顔・開閉カーブとハッシュ確認済みの採用音声Iを同じ時間軸で使いました。
- 864通りの顔角度・目の開閉・視線・発話口の組み合わせで、書き出したSDK 5.0モデルの頂点と不透明度がv38と一致しました。テクスチャ、物理設定、紹介用の開閉カーブはv38と同一です。閉眼時に白目・虹彩・瞳孔が消え、6毛束それぞれのパラメータで対応するメッシュが動きます。
- 6つの配信用表情で、まばたき、視線、開口を重ねてCoreで比較し、表情を外すと同じ入力に対する通常の形へ戻ることを確認しました。嬉しい表情は口角と眉を残し、視線が見えるよう両目の開きに0.72を掛けます。設定付き版では「ひらめき」「やってみよう！」「気づいた」から視線指定を外し、表情中の上下左右の追従を優先しました。紹介用モーションには元の閉じた笑い目を残しました。
- MacのSteam版VTube Studio 1.35.10を起動し、こよみの表示とAuto-Setupが生成した11項目を確認しました。設定付きZIPでは追従を10項目に整理し、開眼・開口・口の形の出力範囲を調整し、6表情・解除・自己紹介のボタンを追加しています。
- Steam版の公式APIで調整済みモデルに検証入力を送り、67条件・1,026サンプルを保存しました。顔角度XYZ、両目と左右個別の閉眼、開き0.45、上下左右の視線、微笑みと開口、6毛束の応答を確認しました。6表情は有効化・解除を確認し、正面と顔X ±8度の計18条件で閉眼・視線・開口が重なっても入力に応答しました。自己紹介モーションがボタンで再生され、終了後に開口が0へ戻ることを確認しました。
- [追従CSV](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification/vts-tracking.csv) · [自己紹介モーションCSV](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification/vts-introduction-motion.csv) · [計測集計](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification/vts-api-results.json)。各定常判定は条件末尾4点の中央値です。実際の顔・声への追従とVTube Studio内での採用音声Iとの同期は未計測です。

独自素材と動画の映像は権利の存在と保有の範囲で[CC BY 4.0](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/LICENSE.md)。比較動画の合成音声は **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** で、CC BY 4.0の対象外です。

[通常版の表情画像](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/preview/expressions.jpg) · [実機の画面確認](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification/vts-window-qa.md) · [画面測定値](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/verification/vts-window-qa.json)

## 移行先のファイル照合

[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/README.md)のうち、下記の13件を確認します。[ルートの SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を作業フォルダー直下に保存し、対象ファイルは `development/vts-sdk50-v1/` 以下の階層を保って配置してください。固定版全体を取得した場合は、そのルートで実行できます。

Python 3 を使い、照合表自体と各ファイルの SHA-256 を確認します。`OK` が13件表示されれば一致です。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

folder = Path("development/vts-sdk50-v1")
files = '''LICENSE.md
VTube-Studio.md
koyomi-vts-v1-sdk50-configured.zip
koyomi-vts-v1-sdk50.zip
preview/expressions-configured.jpg
preview/expressions.jpg
preview/koyomi-v38-vts-comparison.mp4
verification/vts-api-results.json
verification/vts-introduction-motion.csv
verification/vts-tracking.csv
verification/vts-window-qa.json
verification/vts-window-qa.md
verification.json'''.splitlines()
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

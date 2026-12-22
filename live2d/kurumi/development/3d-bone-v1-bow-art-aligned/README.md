# 三輪くるみ 3Dボーン版 v1 — おじぎ原画合わせ開発版

『ためし部』三輪くるみの61ノード3D骨格を使ったLive2D開発版です。0.82秒と1.50秒の斜め45度・真横の参考原画から二の腕・前腕・掌・指の回転を調整しました。おじぎが深くなるにつれて両手を太ももの前へ下ろし、3.78秒で待機に復帰します。右手の説明・左右の重心移動・手振りと、左右10本の指の独立パラメータを引き継いでいます。

## モデルと編集原本

- [VTube Studio用・SDK 5.0 ZIP](artifacts/kurumi-3d-bone-bow-art-aligned-v1-vts-sdk50.zip)
- [Cubism編集原本](artifacts/kurumi-3d-bone-bow-art-aligned-v1.cmo3) · [137層PSD](artifacts/kurumi-3d-bone-bow-art-aligned-v1.psd)
- [再生成用パーツ](artifacts/registered-parts.zip) · [再生成ソース](source/) · [利用条件](LICENSE.md)

開発版のZIPは展開し、同名のモデルフォルダーをVTube StudioのLive2DModelsに配置します。既存のホットキーは、F8が右手の説明、F9が重心移動、F10がおじぎ、F11が手振りです。10本分の個別屈伸モーションも含まれます。[VTube Studio APIのカスタム入力](https://github.com/DenchiSoft/VTubeStudio#adding-new-tracking-parameters-custom-parameters)を使う場合の割り当ては、入力 `KurumiRig`＋左右 `R/L`＋指名 `Thumb/Index/Middle/Ring/Little`、出力 `ParamKurumi`＋指名＋`CurlR/L` です。値は−1で伸ばす、0で通常、＋1で曲げる。カスタム入力は使うプラグインから登録します。

## 原画との比較と確認結果

- 1.50秒の真横では、右手首の原画に対する前後差が28.5 pxから4.9 pxに縮まりました。斜め45度の左手首の横位置差は43.2 pxから3.4 pxです。どちらも骨盤と床の位置をそろえた比較画像上の値です。 [原画と骨格の重ね合わせ](verification/art-arm-comparison/bow-art-arm-overlay.png) · [修正前後の比較動画](verification/bow-hands-before-after.mp4)
- MacのVTube Studio 1.35.10で、通常再生1回、最深姿勢で各指を単独操作する再生10回を確認しました。11回とも両靴の画面上の端の移動は0 pxで、再生後のパラメータは待機値と一致しました。各指を操作している間、ほかの9本の値は変化しませんでした。右手の奥行きは実機の正面表示と書き出し元の骨格を照合しています。 [実機録画](verification/vtube-studio/native-bow-check.mp4) · [代表コマ](verification/vtube-studio/native-bow-four-frames.png) · [指ごとの拡大](verification/vtube-studio/native-bow-fingers.png) · [確認値](verification/vtube-studio/native-check.json)
- 左右の袖口から前腕、前腕から掌に背景が抜ける隙間は見えませんでした。拡大すると本人右の巻き袖外側に薄い二重線、左腕時計の上に肌色の境界が残っています。 [袖口と手元の拡大](verification/vtube-studio/native-bow-cuffs-and-hands.png)

## 再生成

macOS、Cubism Editor 5.3、Java 21、Python 3、NumPy、OpenCV、Pillow、FFmpegが必要です。Cubism Editorを標準以外の場所にインストールした場合は `CUBISM_DIR` に指定します。

1. `./build.sh --stills` を実行します。登録済みパーツを展開し、61ノード骨格、Cubismのキーフォーム、編集原本、SDK 5.0実行モデル、確認画像を書き出します。
2. 腕の近似を再計算する場合は、ビルド前に `python3 source/fit_bow_arms.py` を実行します。原画上の採点位置は [landmarks.json](verification/art-arm-comparison/landmarks.json) にあります。 `python3 source/compare_art_arms.py` で原画と骨格の比較を再出力できます。

[ビルド時のCubism Core検証](verification/core-check.json) · [ファイルのSHA-256](SHA256SUMS)

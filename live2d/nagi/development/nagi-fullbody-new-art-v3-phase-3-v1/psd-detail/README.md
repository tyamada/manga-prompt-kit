# 瀬尾凪 フェーズ3 v1　細部調整版

[編集用CMO3](nagi-phase3-v1-detail.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-detail-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [全567コマの比較](preview/frame-audit/index.html) ／ [検査報告](preview/frame-audit/README.md)

[遠近調整版](../psd-depth/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 変更した4項目

1. 手振りで肘を曲げた際の袖の端を丸め、肘の補完面を広げた。前腕の変形に曲げ角を反映。[変形設定](source/PsdRig.java)
2. 「説明02」から手を起こす途中の掌を切り出し、手首の回転と指の開きに合わせて切り替えた。[原画の抽出](source/extract.py)
3. 顔の左右往復で正面を通過する前後の角度Xを時刻指定原画に合わせて補間し、左右の最大角は±16度を維持。目・眉・鼻・口の横位置と形を調整した。両目と上唇の縦位置には[前版との差の補正値](source/levels.csv)を使用。[動作設定](source/motions.py)
4. 短い前髪の重なり、光沢の動きと耳周辺の毛束を調整。[全コマの部位別比較（顔の左右往復）](preview/frame-audit/regions.csv)

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ157、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

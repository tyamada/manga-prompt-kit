# 瀬尾凪 フェーズ3 v1　動作補間版

[編集用CMO3](nagi-phase3-v1-flow.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-flow-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [全567コマの比較](preview/frame-audit/index.html) ／ [検査報告](preview/frame-audit/README.md)

[細部調整版](../psd-detail/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 変更した4項目

1. 「説明03」から切り出した同じ掌で手を返すように変更。「説明02」への画像切替を外し、指の広がりと長さを連続変形させた。指を開く量に応じて上腕の投影長と手首の角度も補正。[原画の抽出](source/extract.py) ／ [動作設定](source/motions.py)
2. 前腕の肘角度に±25度のキーを追加。曲げが浅いときは肘を丸める補正を止め、深いときは袖端の丸みを広い範囲に分散。肘の補完面も小さくした。
3. 斜め顔で短い前髪の先を持ち上げ、毛束と光沢の横移動、こめかみ、耳の見える面積を調整。[変形設定](source/PsdRig.java)
4. 顔の左右往復の末尾11コマで角度Xの変化を徐々に小さくし、正面へ戻る際の鼻の移動を抑えた。前版の[高さ補正値](source/levels.csv)に角度変更分の補正を加えた。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

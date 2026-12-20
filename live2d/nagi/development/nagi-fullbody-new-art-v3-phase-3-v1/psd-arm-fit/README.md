# 瀬尾凪 フェーズ3 v1　袖・指先調整版

[編集用CMO3](nagi-phase3-v1-arm-fit.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-arm-fit-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[腕・手の立体動作版](../psd-arm-space/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

[説明0.833秒の先行検証](preview/frame-audit/arms/pilot.png) ／ [制御ごとの描画確認](preview/frame-audit/arms/controls.png) ／ [関節・袖・掌の構成](preview/tree.csv) ／ [左右の奥行きと指の制御値](preview/frame-audit/arms/spatial.csv)

1. 説明の前腕で縮んだときの袖の端を内側に巻き、手首に重なる布の位置と掌の前後関係を変更。手のひらを正面にした時の絵から袖と背景側の線を除去。
2. 手を振るときに袖口の根元を広げ、折り返しと肘のしわの重なりを調整。
3. 上腕と前腕の短縮に伴う幅の変化をそれぞれ緩め、前腕の中央から袖口にかけて太さを調整。関節を結ぶ軸長と前後の向きは維持。
4. 画面左の「手を振る」の開いた掌と「説明」の正面向きの掌で計10枚の指先を分離。親のPalmPlaneで全体を傾け、各指の付け根から先だけを曲げる。[指を1本ずつ動かした検査](preview/frame-audit/arms/digit-check.csv)。それ以外の手の絵はDigitBendによる5領域の変形を継続。すべての姿勢で指が独立するわけではない。

[Live2D JUKUの公開講座概要](https://juku.live2dcs.jp/course/course-12/)と[公式の親子関係](https://docs.live2d.com/cubism-editor-manual/combintion-of-parent-child-relation/)を参照。[3D回転表現の設定](https://docs.live2d.com/cubism-editor-manual/apply-3d-rotation-expression-settings/)を参考に回転中心と遠近感を設計し、Cubismのキーフォームを直接生成。エディタの自動推定機能や会員限定素材は使用していない。

[太さの変化を原画・前版と比較](preview/frame-audit/arms/taper.png) ／ [上腕・前腕の奥行きと太さの比較](preview/frame-audit/arms/arm-depth.csv) ／ [輪郭の比較](preview/frame-audit/arms/edges.png) ／ [袖の丸み](preview/frame-audit/arms/roundness.png) ／ [ウエストの描画照合](preview/frame-audit/waist-check.csv) ／ [ウエストの推移](preview/frame-audit/arms/waist-curve.png)。ウエストの変形とタイミングは前版を維持。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNGとお礼のウエスト中央81コマは前版と一致。[呼吸](preview/frame-audit/breath.csv) ／ [顔の左右往復](preview/frame-audit/turn-diff.csv) ／ [口の開閉](preview/frame-audit/mouth-check.csv) ／ [コマ送り](preview/frame-audit/arms/index.html)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

[固定位置での袖の比較](preview/frame-audit/arms/cloth.png)。手振り1.067秒では通しF47の原画の折り目を使用。

回転36、ワープ40、メッシュ188、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

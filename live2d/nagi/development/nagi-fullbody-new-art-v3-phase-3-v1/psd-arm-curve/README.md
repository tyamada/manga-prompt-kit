# 瀬尾凪 フェーズ3 v1　袖の輪郭・指分割版

[編集用CMO3](nagi-phase3-v1-arm-curve.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-arm-curve-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[袖・指先調整版](../psd-arm-fit/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

[説明0.833秒の先行検証](preview/frame-audit/arms/pilot.png) ／ [制御ごとの描画確認](preview/frame-audit/arms/controls.png) ／ [関節・袖・掌の構成](preview/tree.csv) ／ [左右の奥行きと指の制御値](preview/frame-audit/arms/spatial.csv)

1. 手を振る1.033〜1.067秒の肘の外縁と袖口を調整。折り返しを強め、袖の下側が角張らないよう布の端を曲げた。
2. 説明0.833秒で前腕の布と手首の重なりを調整。手首の付け根を袖口に収め、手の向きを前後に補間。
3. 上腕・前腕の前後方向の傾きによる幅の変化を調整。お礼では画面右の袖を手首に向けて絞った。
4. 画面左で、斜めに差し出す手、指を広げる途中、曲げた形、戻す途中の4姿勢を全身原画v3と派生原画から分割。既存2姿勢と合わせ、[6姿勢の変形](preview/frame-audit/arms/digit-poses.png)と[各指の独立性](preview/frame-audit/arms/digit-check.csv)を確認。指先の絵は掌と根元で重ねている。待機・お礼・手の側面など、指が重なる別の絵には引き続き領域ごとの変形を使用。

[Live2D JUKUの公開講座概要](https://juku.live2dcs.jp/course/course-12/)と[公式の親子関係](https://docs.live2d.com/cubism-editor-manual/combintion-of-parent-child-relation/)を参照。[3D回転表現の設定](https://docs.live2d.com/cubism-editor-manual/apply-3d-rotation-expression-settings/)を参考に回転中心と遠近感を設計し、Cubismのキーフォームを直接生成。エディタの自動推定機能や会員限定素材は使用していない。

[太さの変化を原画・前版と比較](preview/frame-audit/arms/taper.png) ／ [上腕・前腕の奥行きと太さの比較](preview/frame-audit/arms/arm-depth.csv) ／ [輪郭の比較](preview/frame-audit/arms/edges.png) ／ [袖の丸み](preview/frame-audit/arms/roundness.png) ／ [ウエストの描画照合](preview/frame-audit/waist-check.csv) ／ [ウエストの推移](preview/frame-audit/arms/waist-curve.png)。ウエストの変形とタイミングは前版を維持。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNGとお礼のウエスト中央81コマは前版と一致。[呼吸](preview/frame-audit/breath.csv) ／ [顔の左右往復](preview/frame-audit/turn-diff.csv) ／ [口の開閉](preview/frame-audit/mouth-check.csv) ／ [コマ送り](preview/frame-audit/arms/index.html)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

[圧縮前の17コマの検算](preview/frame-audit/arms/raw-poses.csv) ／ [固定位置での袖の比較](preview/frame-audit/arms/cloth.png)。手振り1.067秒では通しF47の原画の折り目を使用。

回転36、ワープ40、メッシュ208、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

# 瀬尾凪 フェーズ3 v1　肘・袖口・両手調整版

[編集用CMO3](nagi-phase3-v1-arm-fold.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-arm-fold-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[袖の輪郭・指分割版](../psd-arm-curve/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

[説明0.833秒の先行検証](preview/frame-audit/arms/pilot.png) ／ [制御ごとの描画確認](preview/frame-audit/arms/controls.png) ／ [関節・袖・掌の構成](preview/tree.csv) ／ [左右の奥行きと指の制御値](preview/frame-audit/arms/spatial.csv)

1. 手振りで前腕を返す時の外側の角を曲線に近づけた。SleeveRollを画面左のForeVolumeに追加し、肘から袖口へ布が折れ返る量を時間で変化させる。
2. 説明0.833秒付近は袖口の開きと、布が掌の付け根に重なる位置を調整。袖口の幅を前腕の短縮と連動させた。
3. お礼0.900秒では画面右の前腕中央から手首までの絞りを弱め、袖口に向かう太さの変化を調整。
4. 待機とお礼の左右、手振りと説明の側面の6姿勢で計30枚の指先を分割。既存6姿勢を含め、[単独操作の描画](preview/frame-audit/arms/digit-poses.png)と[メッシュの独立性](preview/frame-audit/arms/digit-check.csv)を確認した。重なりのある指は見える範囲だけを分離している。動かしても指の裏側や隠れた関節が現れる構成ではない。

待機では元の絵を使う。待機の手で指を曲げるときは、本人の右はParamSeparateFingersR、左はParamSeparateFingersLを1にして対応する5本のCurlを操作し、元に戻すときは曲げと切替を0に戻す。付属モーションでは切替も設定済み。[切り替えの比較](preview/frame-audit/arms/hand-switch.png)。

[Live2D JUKUの公開講座概要](https://juku.live2dcs.jp/course/course-12/)と[公式の親子関係](https://docs.live2d.com/cubism-editor-manual/combintion-of-parent-child-relation/)を参照。[3D回転表現の設定](https://docs.live2d.com/cubism-editor-manual/apply-3d-rotation-expression-settings/)を参考に回転中心と遠近感を設計し、Cubismのキーフォームを直接生成。エディタの自動推定機能や会員限定素材は使用していない。

[太さの変化を原画・前版と比較](preview/frame-audit/arms/taper.png) ／ [上腕・前腕の奥行きと太さの比較](preview/frame-audit/arms/arm-depth.csv) ／ [輪郭の比較](preview/frame-audit/arms/edges.png) ／ [袖の丸み](preview/frame-audit/arms/roundness.png) ／ [ウエストの描画照合](preview/frame-audit/waist-check.csv) ／ [ウエストの推移](preview/frame-audit/arms/waist-curve.png)。ウエストの変形とタイミングは前版を維持。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNGとお礼のウエスト中央81コマは前版と一致。[呼吸](preview/frame-audit/breath.csv) ／ [顔の左右往復](preview/frame-audit/turn-diff.csv) ／ [口の開閉](preview/frame-audit/mouth-check.csv) ／ [コマ送り](preview/frame-audit/arms/index.html)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

[圧縮前の17コマの検算](preview/frame-audit/arms/raw-poses.csv) ／ [固定位置での袖の比較](preview/frame-audit/arms/cloth.png)。手振り1.067秒では通しF47の原画の折り目を使用。

回転36、ワープ40、メッシュ240、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

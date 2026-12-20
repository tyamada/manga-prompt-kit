# 瀬尾凪 フェーズ3 v1　おじぎ調整版

[編集用CMO3](nagi-phase3-v1-dip.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-dip-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [お礼の比較動画](preview/frame-audit/bow/bow.mp4) ／ [お礼の検査](preview/frame-audit/bow/README.md) ／ [目幅](preview/frame-audit/eyes/README.md)

[前髪調整版](../psd-sweep/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## お礼の修正

[変形設定](source/PsdRig.java) ／ [動きと表情](source/motions.py) ／ [原画・修正前・修正後](preview/frame-audit/bow/before-after.png)

1. お礼専用の HeadDip を追加。体の傾きから頭の下げ方を独立させ、頭頂、両耳、顎先の軌跡と縦の比率を調整した。
2. 頬と顎を絞り、目、眉、鼻、口を顔の下側へ移動。顎下と首に肌の補完を追加した。
3. 前髪の先を目元へ下ろし、横髪と後ろ髪が肩に沿うよう変形を調整した。
4. 0.800秒では目を開けたままにし、1.100〜1.700秒で閉眼。閉じたまつ毛と、頭を下げながら話す口の開き方を調整した。

前版と待機PNGが一致。Coreで[呼吸133コマ](preview/frame-audit/breath.csv)と[顔の左右往復97コマ](preview/frame-audit/eyes/verification.csv)の描画が一致した。目幅の変更はしていない。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ165、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

# 瀬尾凪 フェーズ3 v1　前腕・指先調整版

[編集用CMO3](nagi-phase3-v1-arc.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-arc-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[袖・手先調整版](../psd-foreshorten/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

1. あいさつは1.200秒付近の肘と手首を離し、手首の角度を補正。曲げたときの袖の両端を丸くした。
2. 説明は0.800〜1.033秒前後で手首の位置・回転と指の開き方を調整。閉じかけの手を追加し、正面の指を伸ばし、開いた指の長さと幅を手の向きに連動させ、線を鮮明にした。袖口の丸みも補正した。
3. お礼は左右の肘を内側に寄せ、画面右の前腕はおじぎの途中と復帰で投影長を伸ばした。
4. 重心移動では画面右上腕の袖を調整。1.233秒付近の前腕の短縮を強めた。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNG、[呼吸133コマ](preview/frame-audit/breath.csv)、[顔の左右往復97コマ](preview/frame-audit/turn-check.csv)が前版と一致。[コマ送り](preview/frame-audit/arms/index.html) ／ [前腕の奥行き推定](preview/frame-audit/arms/depth.csv)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ168、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

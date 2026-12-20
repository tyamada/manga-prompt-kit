# 瀬尾凪 フェーズ3 v1　袖の陰影・手の開き調整版

[編集用CMO3](nagi-phase3-v1-drape.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-drape-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[肘・袖口調整版](../psd-crease/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

1. あいさつの画面左の袖は、[0.800秒の原画](../../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1292.png)から陰影を拾う範囲を広げ、肘の折れ目の向き、上腕の膨らみと前腕の絞りを同じパラメータで調整した。0.600〜1.000秒は手首の位置と手の角度を保ちながら肘を動かした。
2. 説明は[1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)から[1.067秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-1067.png)への移行を調整。1.033秒では手首を7度戻し、指の開きを調整。手首から遠いほど変形を強くした。
3. お礼は画面右の前腕の幅を独立して調整できるようにした。前半は袖の中央を絞り、深いおじぎと起き上がりでは逆に広げる。手首と肘の回転軸の動きは前版を維持。
4. 重心移動では画面右上腕の袖幅の変化を大きくし、0.933秒付近で絞りを強めた。肩と肘に近い部分の補正を弱めた。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNG、[呼吸133コマ](preview/frame-audit/breath.csv)、[顔の左右往復97コマ](preview/frame-audit/turn-check.csv)、[口の開閉63コマ](preview/frame-audit/mouth-check.csv)が前版と一致。[コマ送り](preview/frame-audit/arms/index.html) ／ [前腕の奥行き推定](preview/frame-audit/arms/depth.csv)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ172、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

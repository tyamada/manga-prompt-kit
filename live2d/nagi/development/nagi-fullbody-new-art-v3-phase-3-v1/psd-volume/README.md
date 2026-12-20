# 瀬尾凪 フェーズ3 v1　袖のふくらみ・手の形調整版

[編集用CMO3](nagi-phase3-v1-volume.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-volume-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[前腕の奥行き・袖の丸み調整版](../psd-round/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

1. あいさつの[0.800秒](../../nagi-fullbody-new-art-v3-wave-midpoints-v2/art/wave-1292.png)付近で画面左の肘を左上に移し、手首を保って前腕を伸ばした。上腕の広がりも調整。
2. 説明で画面左の手のひらが正面を向くときに指側を伸ばし、幅と袖口付近の膨らみを調整。差し出しと戻しの指先も調整。
3. お礼の画面右前腕は袖中央のゆとりを増し、袖口に向けて絞った。
4. 重心移動は[0.933秒](../../nagi-fullbody-new-art-v3/art/shift-02.png)の絞りを保ち、前後の原画の幅に応じて画面右上腕の変形を調整。

[袖の丸みの比較](preview/frame-audit/arms/roundness.png) ／ [お礼のウエスト](preview/frame-audit/arms/waist.png) ／ [口の開閉の照合](preview/frame-audit/mouth-check.csv)。スカートのウエストは比較のみ。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNG、[呼吸133コマ](preview/frame-audit/breath.csv)、[顔の左右往復97コマ](preview/frame-audit/turn-check.csv)が前版と一致。[コマ送り](preview/frame-audit/arms/index.html) ／ [前腕の奥行き推定](preview/frame-audit/arms/depth.csv)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ173、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

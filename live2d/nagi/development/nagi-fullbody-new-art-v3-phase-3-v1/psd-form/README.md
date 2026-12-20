# 瀬尾凪 フェーズ3 v1　前腕・手指と斜め顔の形状調整版

[編集用CMO3](nagi-phase3-v1-form.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-form-VTS.zip) ／ [確認動画](preview/psd.mp4) ／ [全567コマの比較](preview/frame-audit/index.html) ／ [検査結果](preview/frame-audit/README.md)

[前版](../psd-motion/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全し、モデルIDを分けた。フェーズ3のデータと全身原画v3から制作。フェーズ2.5 v195の動作用データは転用していない。

## 変更点

1. 手振りの掌は[あいさつ03](../../nagi-fullbody-new-art-v3/art/wave-03.png)から分割し、親指の側と指の開きを合わせた。手首を支点にローカル座標へ戻し、手の開きに沿って幅と表示を変える。
2. [説明03](../../nagi-fullbody-new-art-v3/art/explain-03.png)と[お礼03](../../nagi-fullbody-new-art-v3/art/bow-03.png)から差し出す手と両手を分割。肘から手首までの投影長に合わせて袖の膨らみ・袖口の長さを調整。手振りと説明は上腕・肘・手首の角度と奥行きを同期させ、お礼では両手の指を伸ばした。待機時は元のPSDの手を表示する。
3. [構造表](preview/tree.csv)の Chest → Neck → FaceXY → 各パーツの順に変形。Neck は座標 (322, 204) を支点に角度Zを受ける共通の回転デフォーマ。FaceXY は角度X・Yとお辞儀を受ける32行24列のワープデフォーマ。目・眉・鼻・口にはさらに角度Xのキーを設け、奥側の目の圧縮、眉の長さと高さ、鼻先の曲がり、口角の遠近を調整した。個別の回転デフォーマは設けていない。
4. 頭頂の分け目とハイライト、前髪の先、こめかみ、横髪に異なる移動量を設定。耳の露出、頬の幅と合わせて調整。光沢は原画の毛束と一緒に変形する。

## 検証・再生成

[静止待機](preview/rest.png) ／ [原画比較](preview/comparison.json) ／ [角度別](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3保存・再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、ZIPの内容、動画のデコードを検査。実機・カメラ・マイクは未検証。単独再生は1〜4、F7、F8、通しはF9、表情はF1〜F6。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。手の分割は [extract.py](source/extract.py)、変形は [PsdRig.java](source/PsdRig.java)、動きは [motions.py](source/motions.py) に記載。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

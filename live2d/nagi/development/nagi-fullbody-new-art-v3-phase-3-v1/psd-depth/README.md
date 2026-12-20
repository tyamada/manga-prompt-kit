# 瀬尾凪 フェーズ3 v1　遠近調整版

[編集用CMO3](nagi-phase3-v1-depth.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-depth-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [全567コマの比較](preview/frame-audit/index.html) ／ [検査報告](preview/frame-audit/README.md)

[形状調整版](../psd-form/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 変更した5項目

1. 肩の回転に続く上腕のワープに UpperR/L を追加。肩を基準に上腕の投影長を最大40%短くし、肘の回転支点と補完面を連動させた。今回の動作で短縮を使うのは画面左側（本人の右腕）。[構造](preview/tree.csv)
2. 手振りと説明で上腕・肘・前腕の投影長・手首のキーを調整。前腕のふくらみと袖口の丸みを変更し、説明中に指を広げる中間形を追加。あいさつ03の掌を変形し、説明03の掌と使い分ける。Fan のキーで指の開きと表示を調整した。[動作設定](source/motions.py)
3. Neck の回転と FaceXY のワープに追従させ、角度Xに応じて目・眉を横に移動。横を向いたときの手前の目の幅、鼻先の陰影、口の横幅を調整。目と口の縦位置の設定は前版を維持。
4. 顎先の横移動を増やし、こめかみの毛束と頬の境界、耳の露出を変更。
5. 頭頂の外形を保ちながら分け目の移動量を増やし、前髪の根元・先端、横髪、後ろ髪の変形範囲を分けた。光沢は毛束とともに動く。[変形設定](source/PsdRig.java)

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

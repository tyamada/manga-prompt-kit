# 瀬尾凪 フェーズ3 v1　横髪調整版

[編集用CMO3](nagi-phase3-v1-locks.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-locks-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [顔の左右往復97コマの比較](preview/frame-audit/side-hair/turn.mp4) ／ [検査報告](preview/frame-audit/side-hair/README.md)

[動作補間版](../psd-flow/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 変更した4項目

1. 角度Xに連動するこめかみのワープを左右別に調整し、耳の前の束の傾きと幅を修正。
2. 頬側の細い毛先を主束と分けて変形し、斜め顔で先端が見えるようにした。短い横髪は顔向きに共通のため「説明」など角度Xを使うときにも作用する。[変形設定](source/PsdRig.java)
3. 胸元の長い横髪と補完面に LockCarry を追加。顔が正面を通る前後の移動量を時刻指定原画から調整。
4. LockCurve で下側の曲がりと毛先の長さを調整し、内側の枝は外側より小さく動かす。追加した2パラメータは「顔の左右往復」と通しの該当区間で使用。[動作設定](source/motions.py)

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

# 瀬尾凪 フェーズ3 v1　前髪調整版

[編集用CMO3](nagi-phase3-v1-sweep.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-sweep-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [顔の左右往復97コマの比較](preview/frame-audit/side-hair/turn.mp4) ／ [検査報告](preview/frame-audit/side-hair/README.md)

[こめかみ版](../psd-temple/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 前髪と眉の修正

[原画・前版・今回](preview/frame-audit/side-hair/under/temples.png) ／ [正面に戻る6コマ](preview/frame-audit/side-hair/under/return.png) ／ [お礼の頭部比較](preview/frame-audit/bow/README.md)

[変形設定](source/PsdRig.java)で次の3項目を修正した。

1. 左向きで顔素材の線が眉尻に重なる箇所を肌色で補完。眉は表情パラメータを保ち、角度Xに合わせて正面用の線から先を細く描いた弧へ移行する。
2. 右向きで目に近づく中央の前髪と細い束の先を上げ、下地の端を引き上げた。目尻の上で分かれていた部分に斜めの毛先を作った。
3. 左向きから戻る途中の角度Xに−12と−4のキーを追加。前髪と短い横髪の動きを前後に分散し、耳上の補完を短い横髪の後ろへ引き込むようにした。

元のPSDと動作曲線は保全。角度Xを使う他の動作にも作用する。「お礼」は比較のみ。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ160、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

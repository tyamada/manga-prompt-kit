# 瀬尾凪 フェーズ3 v1　こめかみ版

[編集用CMO3](nagi-phase3-v1-temple.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-temple-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [顔の左右往復97コマの比較](preview/frame-audit/side-hair/turn.mp4) ／ [検査報告](preview/frame-audit/side-hair/README.md)

[横髪垂下版](../psd-fall/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## こめかみの修正

[前版と原画の比較](../psd-fall/preview/frame-audit/side-hair/under/temples/README.md) ／ [原画・修正前・修正後](preview/frame-audit/side-hair/under/temples.png)

- [変形設定](source/PsdRig.java)で左向きの前髪と下地を画面左へ寄せた。根元と毛先で補正を弱め、画面右の短い横髪の上部も前髪の縁に沿わせた。
- 耳上の隙間と眉側の毛束の割れに、左右別の補完メッシュを追加した。首の回転に追従し、角度Xの9点で左右の表示と位置を制御。正面では透明。原画PSDと既存の動作曲線は変更していない。顔を左右に向ける他の動作にも作用する。
- 長い横髪は前版の描画順と胸を親にした変形を維持した。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ158、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

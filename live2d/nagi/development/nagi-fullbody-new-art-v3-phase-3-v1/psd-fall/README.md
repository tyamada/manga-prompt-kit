# 瀬尾凪 フェーズ3 v1　横髪垂下版

[編集用CMO3](nagi-phase3-v1-fall.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-fall-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [顔の左右往復97コマの比較](preview/frame-audit/side-hair/turn.mp4) ／ [検査報告](preview/frame-audit/side-hair/README.md)

[横髪補間版](../psd-strands/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 長い横髪の修正

- [原画の重なり](../psd-strands/preview/frame-audit/side-hair/reference/README.md)に合わせ、長い束・内側・毛先・つなぎの左右計8枚を衣装より手前、耳の縁と顔の補完を含む耳・顔より奥に置いた。短い横髪は手前に残した。
- [デフォーマ](source/PsdRig.java)で長い束の回転の親を Neck から Chest へ変更。専用ワープで顔の向きと傾きに合わせて耳元を動かし、Y243でその影響をゼロにした。胸元の横移動と毛先の曲がりは従来の動作曲線を使用。
- [書き出し](source/extract.py)の際、待機姿の半透明の境界色を維持するため、肌と耳の補完3層の接触部を新しい描画順に合わせて合成し直した。肌補完の輪郭3画素は丸め誤差を避けるため不透明にした。元のPSDは変更していない。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

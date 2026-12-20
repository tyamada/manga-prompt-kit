# 瀬尾凪 フェーズ3 v1　横髪補間版

[編集用CMO3](nagi-phase3-v1-strands.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-strands-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [顔の左右往復97コマの比較](preview/frame-audit/side-hair/turn.mp4) ／ [検査報告](preview/frame-audit/side-hair/README.md)

[横髪調整版](../psd-locks/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 変更した3項目

1. [顔の左右往復](source/motions.py)で、正面通過時の長い横髪の移動を前後のコマへ分散。LockCarry の最大補正を4.55 pxから4.00 pxに変更し、最大になる時刻をF448からF449へ移した。毛先の曲がりと長さを決める LockCurve は前版と同じ。
2. 右向きで画面左の短い束を頬の高さで絞った。耳側は別に幅を調整して毛束の下側だけが細くなるようにした。
3. 左右の頬にかかる枝の伸びを抑え、顔の角度に合わせて手前の枝の不透明度を最大25ポイント下げた。顎付近で長い横髪の上端と後ろ髪を外側に寄せ、短い束との重なりを調整した。[変形設定](source/PsdRig.java)は角度Xを使う他の動作にも作用する。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ156、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

# 瀬尾凪 フェーズ3 v1　腕・手の立体動作版

[編集用CMO3](nagi-phase3-v1-arm-space.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-arm-space-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[袖の丸み・太さ調整版](../psd-taper/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

[説明0.833秒の先行検証](preview/frame-audit/arms/pilot.png) ／ [制御ごとの描画確認](preview/frame-audit/arms/controls.png) ／ [関節・袖・掌の構成](preview/tree.csv) ／ [左右の奥行きと指の制御値](preview/frame-audit/arms/spatial.csv)

1. 肩→肘→手首の回転を親子にして、UpperとDepthを−1〜1の符号付き短縮量に拡張。正は手前、負は奥。上腕の長さは元の軸長×(1−0.40×絶対値)、前腕は×(1−0.78×絶対値)。角度を変えても袖の先端と次の関節を連動させる。Rは本人の右（画面左）。
2. SleeveとForeVolumeで前後の太さとふくらみを変え、ArmTwistとForeTwistで布の回り込みを調整。前腕が奥へ回るキーでは描画順を下げる。左右にInnerCuffとOuterCuffを描き足し、CuffOpenで内側と手前の縁を開く。
3. 手首の下にPalmPlaneを置き、HandPitchで手の前後の傾き、HandRollで掌のひねり、HandDepthで遠近による大きさを補正した。掌、側面、手の甲の見えは従来のポーズ別素材と組み合わせた。素材の自動360度回転はできない。
4. その下のDigitBendで親指から小指まで5領域を別々に曲げる。手の絵を共有するので隣り合う指にも変形が及ぶ。指骨や個別の指絵を独立に回す構成ではない。
5. あいさつ、説明、お礼、重心移動に制御曲線を追加。顔の左右往復と口の開閉は既存姿勢を使用。お礼では上腕が奥、手首が手前に戻ると仮定。重心移動では肩の左右で上腕の向きに差をつけた。前腕の負側は可動確認用で、通し動作では前方への短縮を使用。

[Live2D JUKUの公開講座概要](https://juku.live2dcs.jp/course/course-12/)と[公式の親子関係](https://docs.live2d.com/cubism-editor-manual/combintion-of-parent-child-relation/)を参照。[3D回転表現の設定](https://docs.live2d.com/cubism-editor-manual/apply-3d-rotation-expression-settings/)を参考に回転中心と遠近感を設計し、Cubismのキーフォームを直接生成。エディタの自動推定機能や会員限定素材は使用していない。

[太さの変化を原画・前版と比較](preview/frame-audit/arms/taper.png) ／ [上腕・前腕の奥行きと太さの比較](preview/frame-audit/arms/arm-depth.csv) ／ [輪郭の比較](preview/frame-audit/arms/edges.png) ／ [袖の丸み](preview/frame-audit/arms/roundness.png) ／ [ウエストの描画照合](preview/frame-audit/waist-check.csv) ／ [ウエストの推移](preview/frame-audit/arms/waist-curve.png)。ウエストの変形とタイミングは前版を維持。

[手の素材](source/extract.py)は[あいさつ1.200秒](../../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png)、[説明02](../../nagi-fullbody-new-art-v3/art/explain-02.png)、[説明0.900秒](../../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0900.png)、[説明1.000秒](../../nagi-fullbody-new-art-v3-explain-midpoints-v1/art/explain-1200.png)の原画から手を分離し、手首中心に向きをそろえた。動作曲線はフェーズ3 v1の前版を調整。

待機PNGとお礼のウエスト中央81コマは前版と一致。[呼吸](preview/frame-audit/breath.csv) ／ [顔の左右往復](preview/frame-audit/turn-diff.csv) ／ [口の開閉](preview/frame-audit/mouth-check.csv) ／ [コマ送り](preview/frame-audit/arms/index.html)

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ40、メッシュ178、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

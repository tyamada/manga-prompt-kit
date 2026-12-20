# 瀬尾凪 フェーズ3 v1　原画PSD・動作調整版

[編集用CMO3](nagi-phase3-v1-motion.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-motion-VTS.zip) ／ [6動作の無音動画](preview/psd.mp4) ／ [全567フレーム比較](preview/frame-audit/index.html) ／ [検査報告](preview/frame-audit/README.md)

[修正前のモデル](../psd-rig/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全して別IDで出力した開発版。素材はフェーズ3のもの。v195のモデルデータは使っていない。元の131層と既存補助10枚に、境界用8枚、下地3枚、手の中間形2枚を追加して154メッシュ。回転36、ワープ34、テクスチャ1枚。[構造表](preview/tree.csv)

## 変更した5項目

1. 袖、前腕、スカート両端、後ろ髪の外縁の不透明度64超の連結領域を調べ、小さな孤立片を取り込み時に別メッシュへ移した。静止時は元と同じ親で表示し、動作中は ParamSeparate と顔向きXで隠す。PSD自体は変更していない。
2. 首側の残線を覆う JawShade、前髪と奥の毛の下地を追加。毛束の揺れと後頭部への顔向きの影響を弱めた。完全な実時間物理演算は未実装。
3. [動作の設定](source/motions.py)で腕の上げ下げ、まばたき、視線、発話、お辞儀の両手、重心移動の振れ幅を調整。全6動作の長さと通しの開始フレームは維持。
4. 上腕の付け根と手首のつなぎを変更。ParamDepthR/L で肘から手首までの投影長と袖の変形を連動。手振りと説明は通常の手から途中の形を経て開いた手へ変える。左右の入力は本人基準、PSDの接尾辞は画面基準。
5. 顔の横向きで顎と頬の移動量、奥側の圧縮、手前と奥の耳の見え方を変更。お辞儀の顔の上下変形と半閉眼キーを調整し、開口時の口内を拡大して歯の白さを抑えた。[角度](preview/angles.png) ／ [表情](preview/expressions.png)

## 確認と再生成

[待機姿](preview/rest.png)は修正前のCore描画と全画素が一致。[全身原画との比較](preview/comparison.png)ではRGB平均絶対差0.0971。補完を重ねた際の差などを含む。[原画比較値](preview/comparison.json) ／ [座標表](preview/landmarks.csv) ／ [角度別の頂点平均](preview/probe.csv) ／ [再生検査](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

CMO3の保存・再読込、Coreでの角度15姿勢、PSD全131層の初期表示、両目・眉・鼻・口・耳の追従、6表情、6動作と呼吸の開始終了、動画のデコード、ZIP内のファイル一致を検査。単独再生は1〜4、F7、F8。通しはF9、表情はF1〜F6。Windows版VTube Studio実機やカメラ・マイクでの動作は未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規の外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、psd-tools、メイリオを使用。フレーム再照合は別途、検査報告末尾の手順で行う。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。原画の分割・補完と変形、動き付け。奥の後ろ髪の生成経緯は原画PSDの記録に記載。

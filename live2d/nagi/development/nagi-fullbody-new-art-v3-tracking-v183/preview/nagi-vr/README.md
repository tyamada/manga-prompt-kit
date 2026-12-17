# 瀬尾凪 Live2D v183とVRoid v01-alpha44の「顔の左右往復」

[通し版の比較](compare.mp4) ／ [1/4倍速](slow.mp4) ／ [単体版の比較](single.mp4) ／ [F72](comparison.png) ／ [全コマの計測](positions.csv) ／ [Blender用アクション](Nagi183-actions.blend)

[alpha44の確認シーン](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/nagi-vroid-v01-alpha44.md)の顔と衣装はalpha43と共通。alpha44の8秒の表情デモを、v183の30 fps・F0〜96（0.000〜3.200秒）の入力から新たに作った動きに差し替えた。通し版は全編のF398〜494。Blender上のフレーム番号は区間Fに1を加える。音声なし。

| VRの動画 | Live2Dの参照元 | 再現方法 |
|---|---|---|
| [turn](alpha44-turn.mp4) | [単体](../../runtime/motions/TurnCheck.motion3.json) | 顔向きの数値をそのまま度数に使用。開眼のまま |
| [continuity](alpha44-continuity.mp4) | [通し](../../runtime/motions/ContinuityCheck.motion3.json) | 同じ水平角に視線とまばたきを追加 |
| [matched](alpha44-matched.mp4) | 通し | 左右それぞれの角度に一定の倍率を掛けて振れ幅を合わせた比較用の動き |

## 読み取り

等速と低速の左はLive2D、中央はmatched、右はcontinuity。両モデルの正面の虹彩間隔を86 pxに換算。Live2Dの顔向き入力は−14.65〜+15.10。VRに直接度数として使うと、鼻先の変位は−30.8〜+31.8 px。中央はv183の設定値−74、+77 pxに合わせて、鼻先の頂点を使い−37.51°、+39.33°と求めた。角度の換算はこのモデルとカメラ専用。

|区間秒|通し秒|v183 鼻X|matched 鼻X|v183 顎X|matched 顎X|
|---|---|---:|---:|---:|---:|
|0.000|13.267|324.4|324.0|326|324.0|
|0.800|14.067|250.3|250.0|276|270.2|
|2.000|15.267|355.9|366.3|342|354.8|
|2.400|15.667|401.7|401.0|380|380.0|
|2.800|16.067|355.8|369.0|341|356.7|

- 左右の端での顎先の変位はv183が−50、+54 px、matchedが−53.8、+56.0 px。鼻と顎の振れ幅の関係は近い。
- 鼻Xの絶対差は97コマ平均3.9 px、最大13.2 px（F84）。右を向く途中のF60で凪のLive2Dはまだ正面寄り。戻りのF84では先に正面へ寄る。顎と両目も同方向にずれるので、鼻だけの差とは考えにくい。
- 前回の修正区間F52→53とF91→92の鼻の横移動はv183が+2.4、−3.0 px、matchedが+3.2、−3.0 px。急な線の交代は見られない。
- 視線を加えないVR単体は虹彩の高さが一定。通しではVRの虹彩が開眼中に最大約4 px上下する。眼球の向きと目の輪郭の高さは別に扱う必要がある。両端での虹彩間隔はv183が左右とも約65 px、matchedが約68、67 px。

## 条件と再生方法

alpha44の頭・首・胸・背骨への水平角の配分60・24・11・5%を使用。視線はLive2Dの眼球入力1を10度に換算し、閉眼量は1から開眼度を引いた値。専用の眉や口の変形、発話、alpha44の元デモの笑顔やうなずきは加えていない。髪の揺れは90 Hzで計算して保存。通しは次の動作に続くため閉眼で終わる。再生時はSpring Boneの再計算をオフにする。

アクションファイルにはモデルを含めていない。Blender 5.3でalpha44のシーンを開き、ファイルメニューのアペンドからActionを選択。Nagi183-版名-Rigをアーマチュア、同じ版のFaceを顔のシェイプキーに指定。1〜97フレーム、30 fps。保存したアクション6件のフレーム範囲とモデル非同梱を確認した。

## 検証と再作成

Blender 5.3.0とVRM Add-onで[build.py](build.py)を実行。alpha44-motion.blendを開いた状態で引数に作業フォルダーを指定する。開き直した作業シーンに[verify.py](verify.py)と[render.py](render.py)をそれぞれ同じ引数で実行。[compare.py](compare.py)に同じフォルダーを渡す。比較にはPython、OpenCV、NumPy、Pillow、メイリオ、FFmpegを使用。

全291コマで保存した頭部水平角と閉眼量を照合。後ろ髪・前の毛束とブラウス・スカートの4組で交差は0件。フレーム間や別アプリの物理は未検証。VRの鼻・顎はFaceの頂点3213・2044、虹彩は各メッシュの外接範囲の中心。閉眼時のVR虹彩は隠れた頂点の位置。Live2Dは動画上の短線・肌の下端・目周辺の画像照合で、まばたき中の虹彩は空欄。座標は共通の拡大画面での目安で、描線と形状の違いを含む。

原案・設定画 © こまいろ日和／校内くらし試作部、[CC BY 4.0](../../../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。[alpha44制作スクリプト](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/build_vroid_face_motion.py)をもとに検証用に作成。元のLive2D通し音声はVOICEVOX:波音リツ。比較映像は無音。

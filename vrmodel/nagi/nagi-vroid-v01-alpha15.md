# 瀬尾凪 VRoid Studio版 v01-alpha15

[VRM 1.0](nagi-vroid-v01-alpha15.vrm) · [反対側22°のBlender再生シーン](nagi-vroid-v01-alpha15-opposite22-motion.blend) · [胸元の外観比較](nagi-vroid-v01-alpha15-comparison.png) · [交差フレーム比較](nagi-vroid-v01-alpha15-roll-test.png) · [全6条件の計測JSON](nagi-vroid-v01-alpha15-roll-test.json)

[alpha14](nagi-vroid-v01-alpha14.md)では、胸元の左右の毛束の主に下半分がブラウスと交差し、反対側11°では左の毛先がスカートにも交差していた。左右の胸元の毛束を最大36 mm前に出し、毛先を最大24 mm上げた。法線と基準姿勢も合わせ、両毛束のSpring Boneの剛性を2.4、減衰を0.88、重力を0.025とした。変更範囲を胸元の2束の形状、ボーン、Spring Boneと対応するバインド行列に限定した。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、前回と同じ傾き、タイミング、目線と表情を再現した。条件ごとにSpring Boneを60 Hzで計算し、焼き込んだシーンを開き直して、評価済みメッシュの三角形の交差を各145フレームで数えた。表の角度は頭と首の設定値の絶対値の和。

| 首の傾き | 同じ側 胸元とブラウス | 反対側 胸元とブラウス | 反対側 胸元とスカート |
| --- | ---: | ---: | ---: |
| 11° | 0 → 0 | 21 → 0 | 4 → 0 |
| 16.5° | 39 → 0 | 23 → 0 | 0 → 0 |
| 22° | 47 → 0 | 45 → 0 | 0 → 0 |

数字は145フレーム中で交差したフレーム数。前回と同じ側での胸元の毛束とスカート、後ろ髪とブラウス・スカートは、全条件で交差0。左右15°の頭振りも、全121ステップで4組とも交差0だった。

外観比較は、反対側22°で前回のブラウス交差が最大だった121フレームと、通常へ戻る145フレーム。調整後は前の毛束がブラウスを横切って欠けて見える箇所がなくなった。22°を超える首の傾き、腕や胴を同時に動かす場合、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_front_lock_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_front_lock_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha14 VRM](nagi-vroid-v01-alpha14.vrm)。シーンと計測の再生成には[alpha13と同じ手順](nagi-vroid-v01-alpha13.md)で、尺度 ±1、±1.5、±2 を指定する。共通の髪変形処理を使ってalpha14も再生成し、SHA-256が一致することを確認済み。

今回のVRMのSHA-256は `29dd4e480c22995ca9af0577d9884bad3bda446cc211cec77835d01f7f23a101`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

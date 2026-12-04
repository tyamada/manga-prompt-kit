# 瀬尾凪 VRoid Studio版 v01-alpha11

[VRM 1.0](nagi-vroid-v01-alpha11.vrm) · [Blender動作確認シーン](nagi-vroid-v01-alpha11-motion.blend) · [襟と胸元の外観比較](nagi-vroid-v01-alpha11-comparison.png) · [交差フレームの比較](nagi-vroid-v01-alpha11-clearance.png) · [前版の計測](nagi-vroid-v01-alpha11-baseline-clearance.json) · [今回の計測](nagi-vroid-v01-alpha11-clearance.json)

[alpha10の首を傾ける動作](nagi-vroid-v01-alpha10.md)でブラウスと交差した頂点を、最大スキンウェイトのボーン別に調べた。後ろ髪では短いチェーン10の中段に51頂点、胸元では右の毛束の第3・第4ボーンに計74頂点が集中した。後ろ髪は襟の高さで片側を外・後方に滑らかに広げ、右の胸元の毛束はSpring Boneの剛性を1.8、減衰を0.88に設定した。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5を使用。頭8度・首3度を傾けて通常に戻る前版と同じ動作を60 fpsで焼き込み、評価済みメッシュの三角形の交差を145フレームすべてで数えた。前後の毛束を、それぞれブラウスとスカートに照合した。

| 対象 | alpha10で交差したフレーム | alpha11で交差したフレーム | 最大交差三角形ペア数 |
| --- | ---: | ---: | ---: |
| 後ろ髪とブラウス | 64 | 43 | 38 → 34 |
| 胸元の毛束とブラウス | 45 | 0 | 74 → 0 |
| 後ろ髪とスカート | 0 | 0 | 0 → 0 |
| 胸元の毛束とスカート | 0 | 0 | 0 → 0 |

[alpha08と同じ左右15度の頭振り](nagi-vroid-v01-alpha08.md)でも、121ステップで4組とも交差0だった。確認シーンは首を傾けた84フレーム目で開く。残る43フレームの位置と交差数は計測JSONに記録した。別方向の首の傾き、大きな頭振り、腕や胴を同時に動かす場合、配信アプリでの挙動は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_roll_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_roll_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha09 VRM](nagi-vroid-v01-alpha09.vrm)。動作の焼き込みには[alpha10のスクリプト](build_vroid_expression_motion.py)を使用できる。再計測は `-b 入力.blend --python-exit-code 2 --python verify_vroid_motion_clearance.py -- 出力.json` と指定する。VRMのSHA-256は `a37fbab3388443675f4964283bb2fdd2e9930b7ed7985ffd1209339519af7e64`。

VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

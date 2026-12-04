# 瀬尾凪 VRoid Studio版 v01-alpha17

[VRM 1.0](nagi-vroid-v01-alpha17.vrm) · [同じ側の複合動作](nagi-vroid-v01-alpha17-combined-same-motion.blend) · [反対側の複合動作](nagi-vroid-v01-alpha17-combined-opposite-motion.blend) · [外観比較](nagi-vroid-v01-alpha17-comparison.png) · [交差フレーム数](nagi-vroid-v01-alpha17-body-motion.png) · [全8条件の計測JSON](nagi-vroid-v01-alpha17-body-motion.json)

[alpha16の動作検証](nagi-vroid-v01-alpha16.md)で交差した毛束をフレームごとに調べた。ひねりでは長い毛束11・14がブラウスの袖側と交差したため、該当する高さで最大44 mm後方へ寄せ、Spring Boneの剛性1.6・減衰0.83に調整した。3動作同時では肩付近の短い毛束02・10が交差したため、該当箇所を最大22 mm上方・11 mm外側・14 mm後方へ寄せた。毛束02のSpring Boneには剛性2.4・減衰0.84を設定した。形状の変更は4束にウェイトを持つ頂点に限定し、法線と該当する髪ボーンの基準姿勢・逆バインド行列も合わせた。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、前回と同じ8条件を再現した。首傾け16.5°と片腕上げ・胴のひねり・前屈をそれぞれ組み合わせ、22°では3動作を同時に行った。左右それぞれ、目線、表情、身体の回転とタイミングが前回の設定と一致することを確認した。Spring Boneを60 Hzで焼き込んだシーンを開き直し、全145フレームで評価済みメッシュの三角形の交差を数えた。

| 首傾けに加えた動作 | 後ろ髪とブラウス・前回と同じ側 | 後ろ髪とブラウス・反対側 |
| --- | ---: | ---: |
| 片腕上げ（16.5°） | 0 → 0 | 0 → 0 |
| 胴のひねり（16.5°） | 22 → 0 | 23 → 0 |
| 前屈（16.5°） | 0 → 0 | 0 → 0 |
| 3動作同時（22°） | 33 → 0 | 26 → 0 |

胸元の毛束とブラウス・スカート、後ろ髪とスカートは全8条件で交差0。左右15°の頭振りでは121ステップの4組とも交差0だった。外観比較には前回に交差したひねりの84フレーム目と、反対側の複合動作90フレーム目を使用した。歩行、今回の範囲を超える角度、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_body_motion_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_body_motion_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha15 VRM](nagi-vroid-v01-alpha15.vrm)。動作の焼き込み・再計測は[alpha16の手順](nagi-vroid-v01-alpha16.md)を参照。

VRMのSHA-256は `6f47c02d0189d8733f2d01da19c6278dd19daf1265c3e9c0daaf403dac542806`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

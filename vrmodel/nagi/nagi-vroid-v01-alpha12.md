# 瀬尾凪 VRoid Studio版 v01-alpha12

[VRM 1.0](nagi-vroid-v01-alpha12.vrm) · [Blender動作確認シーン](nagi-vroid-v01-alpha12-motion.blend) · [外観比較](nagi-vroid-v01-alpha12-comparison.png) · [交差フレーム比較](nagi-vroid-v01-alpha12-clearance.png) · [計測JSON](nagi-vroid-v01-alpha12-clearance.json)

[alpha11](nagi-vroid-v01-alpha11.md)で残った交差は、首を傾けたときに短い後ろ髪のチェーン10の中段が肩の上面に下がる箇所に集中していた。肩付近の毛束を最大30 mm上方、8 mm後方に移し、周囲へ滑らかにつないだ。シェーディング用の法線、該当範囲の髪ボーンの基準位置と逆バインド行列も形状に合わせた。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、前版と同じ頭8度・首3度の傾きと、目線・表情・閉眼・母音のキーを使った。Spring Boneを1/60秒刻みで計算し、再生用シーンに焼き込んだ。確認シーンを開き直して、開始から通常へ戻るまでの145フレームで評価済みメッシュの三角形の交差を計測した。

| 照合した部位 | alpha11で交差したフレーム | alpha12で交差したフレーム | 最大交差三角形ペア数 |
| --- | ---: | ---: | ---: |
| 後ろ髪とブラウス | 43 | 0 | 34 → 0 |
| 胸元の毛束とブラウス | 0 | 0 | 0 → 0 |
| 後ろ髪とスカート | 0 | 0 | 0 → 0 |
| 胸元の毛束とスカート | 0 | 0 | 0 → 0 |

[左右15度の頭振り](nagi-vroid-v01-alpha08.md)でも121ステップの4組とも交差0だった。外観比較は首を傾けた84・110フレーム目。別方向やさらに大きい角度での首の傾き、腕や胴を同時に動かす場合、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_shoulder_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_shoulder_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha11 VRM](nagi-vroid-v01-alpha11.vrm)。動作の焼き込みには[alpha10のスクリプト](build_vroid_expression_motion.py)を使用できる。再計測は `-b 入力.blend --python-exit-code 2 --python verify_vroid_motion_clearance.py -- 出力.json` と指定する。[計測スクリプト](verify_vroid_motion_clearance.py)

VRMのSHA-256は `a93765d50736d76a72493cd5fc67b738a81c2b48b0ef211695a2048a6c6c335b`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

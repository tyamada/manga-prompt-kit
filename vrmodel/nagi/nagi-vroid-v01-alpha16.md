# 瀬尾凪 VRoid Studio版 v01-alpha16 動作検証

[交差フレーム数](nagi-vroid-v01-alpha16-body-motion.png) · [各動作の姿勢](nagi-vroid-v01-alpha16-body-poses.png) · [全8条件の計測JSON](nagi-vroid-v01-alpha16-body-motion.json) · [同じ側の複合動作](nagi-vroid-v01-alpha16-combined-same-motion.blend) · [反対側の複合動作](nagi-vroid-v01-alpha16-combined-opposite-motion.blend)

[alpha15のVRM 1.0](nagi-vroid-v01-alpha15.vrm)で、首傾けに腕・胴の動きを加えた。片腕上げ・体幹のひねり・前屈をそれぞれ首傾け16.5°（頭12°＋首4.5°）と組み合わせ、3動作同時は22°（頭16°＋首6°）で検証した。各動作を前回と同じ側と反対側で行った。

片腕上げは傾ける側の上腕を下げた姿勢から外向きに45°上げた。ひねりは背骨8°と胸12°を傾ける側へ回し、前屈は背骨6°と胸9°を前へ倒した。前回と同じ目線・表情と145フレームの進行に合わせて、これらの角度を各ボーンに適用した。

## Blender検証

ダウンロード版Blender 5.3.0とVRM Add-on for Blender 4.10.5を使用。条件ごとにVRMを読み込み、Spring Boneを60 Hzで焼き込んだ。シーンを開き直して腕・胴の回転を照合し、各145フレームの評価済みメッシュで三角形の交差を計測した。数字は交差したフレーム数。

| 動作と首の傾き | 側 | 胸元とブラウス | 胸元とスカート | 後ろ髪とブラウス | 後ろ髪とスカート |
| --- | --- | ---: | ---: | ---: | ---: |
| 片腕上げ 16.5° | 前回と同じ側 | 0 | 0 | 0 | 0 |
| 片腕上げ 16.5° | 反対側 | 0 | 0 | 0 | 0 |
| ひねり 16.5° | 前回と同じ側 | 0 | 0 | 22 | 0 |
| ひねり 16.5° | 反対側 | 0 | 0 | 23 | 0 |
| 前屈 16.5° | 前回と同じ側 | 0 | 0 | 0 | 0 |
| 前屈 16.5° | 反対側 | 0 | 0 | 0 | 0 |
| 3動作同時 22° | 前回と同じ側 | 0 | 0 | 33 | 0 |
| 3動作同時 22° | 反対側 | 0 | 0 | 26 | 0 |

胸元の毛束は全8条件でブラウス・スカートとの交差0だった。後ろ髪とブラウスの交差は、ひねりと3動作同時で両側に発生した。最大交差三角形ペア数は、ひねり単独の前回と同じ側で144、反対側で122、3動作同時ではそれぞれ10、14。各角度の首傾け単独は、alpha15の計測で4組とも交差0だった。ひねりだけを加えた条件の最大交差フレームでは、前回と同じ側で後ろ髪の毛束14、反対側で毛束11に交差頂点が集中した。3動作同時の姿勢画像では、同じ側で毛束10、反対側で毛束02が該当した。

姿勢画像には、交差した三角形ペアの合計が最大のフレームを使用した。交差がない条件は84フレーム目。今回の範囲は片腕の上げ下げ、体幹のひねり・前屈とその組み合わせ。歩行や別方向への腕の動き、配信アプリでの挙動は未確認。

## 再生成と出典

[動作生成スクリプト](build_vroid_expression_motion.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_expression_motion.py -- 入力.vrm 出力フォルダ --roll-scale -2 --output-stem nagi-vroid-v01-alpha16-combined-opposite --no-render --body-motion combined` と実行する。動作は `arm`、`twist`、`bend`、`combined`。傾きの尺度は検証条件に対応する ±1.5 または ±2 を使う。再計測は `-b 入力.blend --python-exit-code 2 --python verify_vroid_motion_clearance.py -- 出力.json`。[計測スクリプト](verify_vroid_motion_clearance.py)

今回の成果物はalpha15の動作検証。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

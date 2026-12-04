# 瀬尾凪 VRoid Studio版 v01-alpha21 右足始動の検証

[交差フレーム数](nagi-vroid-v01-alpha21-start-test.png) · [静止から歩行までの姿勢](nagi-vroid-v01-alpha21-start-poses.png) · [全5条件の計測JSON](nagi-vroid-v01-alpha21-start-test.json) · [首の傾きなしのBlenderシーン](nagi-vroid-v01-alpha21-start-neutral.blend) · [反対側22°のBlenderシーン](nagi-vroid-v01-alpha21-start-opposite22.blend)

[alpha19 VRM 1.0](nagi-vroid-v01-alpha19.vrm)を使い、両足で静止してから左足へ荷重を移し、右足を踏み出して歩行周期へ移る動作を作った。1〜24フレームは静止、25〜38フレームは荷重移動、39〜62フレームは右足の振り出し、63フレーム目で最初の接地。腕振りと骨盤・胸の回旋は右足始動に合わせて位相を反転した。そこから0.70 m/s、1周期1.10秒の直進歩行を3周期計測した。首を傾ける条件では25フレーム目から傾きを加え、最初の一歩の途中の53フレーム目で最大角を取る。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、首の傾きなし、前回と同じ側と反対側それぞれ16.5°・22°を検証した。Spring Boneは条件ごとに60 Hzで計算し、シーンを開き直して全261フレームのメッシュの三角形交差を数えた。再読み込み後の足首座標から、静止中の足と最初の接地までの支持脚が1 mm未満の範囲にとどまること、右足首が約7.5 cm上がり、約38.5 cm前方へ接地することを確認した。右足首の62〜63フレーム間の移動量が5 mm未満で、接地前後に足が跳ばないことも確認した。首の角度と前進速度も照合した。

| 条件 | 胸元とブラウス | 胸元とスカート | 後ろ髪とブラウス | 後ろ髪とスカート |
| --- | ---: | ---: | ---: | ---: |
| 傾きなし | 0 | 0 | 0 | 0 |
| 前回と同じ側16.5° | 0 | 0 | 0 | 0 |
| 反対側16.5° | 0 | 0 | 0 | 0 |
| 前回と同じ側22° | 0 | 0 | 0 | 0 |
| 反対側22° | 0 | 0 | 0 | 0 |

数値は261フレーム中の交差フレーム数。姿勢画像は反対側22°の条件。 最初の接地前（1〜62フレーム）と接地以降（63〜261フレーム）の両方で、全5条件の4組とも交差0だった。

姿勢画像では、踏み出す脚に沿ってスカートの裾が持ち上がる。最初の一歩は右足始動のゆっくりした直進。左足始動は[alpha20の検証記録](nagi-vroid-v01-alpha20.md)を参照。走行、方向転換、段差、配信アプリでの動作は未確認。

## 再生成と出典

[歩行生成スクリプト](build_vroid_walking_motion.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_walking_motion.py -- 入力.vrm 出力.blend --tilt=22 --source-sha SHA256 --from-stand --lead-foot right` と実行する。傾きは前回と同じ側が負、反対側が正。今回の入力SHA-256は `284bc53aa636346e87616223ec9de46a3a999dfb5898ee31a8f745aa6d1a6aa6`。保存したシーンを[計測スクリプト](verify_vroid_motion_clearance.py)で再検証できる。

VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

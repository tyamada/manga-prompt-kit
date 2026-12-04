# 瀬尾凪 VRoid Studio版 v01-alpha18 歩行検証

[交差フレーム数](nagi-vroid-v01-alpha18-walk-test.png) · [歩行中の姿勢](nagi-vroid-v01-alpha18-walk-poses.png) · [全5条件の計測JSON](nagi-vroid-v01-alpha18-walk-test.json) · [同じ側22°のBlenderシーン](nagi-vroid-v01-alpha18-walk-same22.blend) · [反対側22°のBlenderシーン](nagi-vroid-v01-alpha18-walk-opposite22.blend)

[alpha17 VRM 1.0](nagi-vroid-v01-alpha17.vrm)で、ゆっくりとした直進歩行を制作した。歩行速度は0.70 m/s、1周期は1.10秒で3周期を収録した。支持脚の足首位置を固定し、反対側の脚を持ち上げる。腕は左右交互に振り、骨盤と胸の回旋を反対方向に入れた。首は水平の条件に加え、前回と同じ側と反対側それぞれに16.5°・22°傾けた。頭と首への角度配分は前回と同じ8対3。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、各条件のSpring Boneを60 Hzで計算した。焼き込んだシーンを開き直し、各199フレームで評価済みメッシュの三角形の交差を数えた。傾けた条件では34フレーム目を傾き開始のキーとし、67〜133フレーム目で最大角を保持した。再読み込み後に足首の軌道を測り、同じ足を支持脚とした連続フレーム間の移動は全条件で1 mm未満だった。

| 条件 | 胸元とブラウス | 胸元とスカート | 後ろ髪とブラウス | 後ろ髪とスカート |
| --- | ---: | ---: | ---: | ---: |
| 首の傾きなし | 0 | 0 | 6 | 0 |
| 前回と同じ側16.5° | 0 | 0 | 6 | 0 |
| 反対側16.5° | 0 | 0 | 6 | 0 |
| 前回と同じ側22° | 0 | 0 | 6 | 0 |
| 反対側22° | 0 | 0 | 6 | 0 |

後ろ髪とブラウスの交差は全条件で、首を傾ける前の3〜8フレーム目に限られた。最大交差三角形ペア数は87。9〜199フレーム目は4組とも交差0だった。今回の歩行は歩行周期から始まるため、静止姿勢から最初の一歩へ移る動作、走行、方向転換、配信アプリでの動作は未確認。

## 再生成と出典

[歩行生成スクリプト](build_vroid_walking_motion.py)は、VRM Add-onを有効にしたBlenderで `-b --python-exit-code 2 --python build_vroid_walking_motion.py -- 入力.vrm 出力.blend --tilt=-22` と実行する。角度は前回と同じ側が負、反対側が正。再計測は `-b 入力.blend --python-exit-code 2 --python verify_vroid_motion_clearance.py -- 出力.json`。[計測スクリプト](verify_vroid_motion_clearance.py)

今回の使用VRMはalpha17。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

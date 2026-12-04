# 瀬尾凪 VRoid Studio版 v01-alpha19

[VRM 1.0](nagi-vroid-v01-alpha19.vrm) · [首の傾きなしの歩行シーン](nagi-vroid-v01-alpha19-walk-neutral.blend) · [反対側22°の歩行シーン](nagi-vroid-v01-alpha19-walk-opposite22.blend) · [外観比較](nagi-vroid-v01-alpha19-comparison.png) · [交差フレーム数](nagi-vroid-v01-alpha19-walk-test.png) · [全5条件の計測JSON](nagi-vroid-v01-alpha19-walk-test.json)

[alpha18の検証](nagi-vroid-v01-alpha18.md)で歩行開始直後に交差した頂点を、最大スキンウェイトのボーン別に調べた。後ろ髪の毛束11の第3・第4ボーンに、それぞれ計35・39頂点が集中していた。袖にかかる高さで同じ毛束の形状を最大30 mm後方へ寄せ、境界を滑らかにつないだ。法線と毛束11の該当ボーンの基準位置・逆バインド行列を合わせた。表情、材質、Spring Bone設定と胸元の毛束の形状はalpha17と一致する。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、前回と同じ0.70 m/s、1周期1.10秒の直進歩行を3周期、60 Hzで再生成した。首の傾きなし、左右16.5°、左右22°の5条件で、焼き込んだシーンを開き直し、199フレームの評価済みメッシュを計測した。傾きのタイミングと支持脚の足首軌道の検証値も前回と照合した。

| 歩行条件 | 後ろ髪とブラウス | 後ろ髪とスカート | 胸元とブラウス | 胸元とスカート |
| --- | ---: | ---: | ---: | ---: |
| 首の傾きなし | 6 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 前回と同じ側16.5° | 6 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 反対側16.5° | 6 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 前回と同じ側22° | 6 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 反対側22° | 6 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

数字は199フレーム中の交差フレーム数。後ろ髪とブラウスの最大交差三角形ペア数も全条件で87から0になった。

外観比較には前回の最大交差フレーム5と、交差が最後に見られたフレーム8を使った。歩行周期から始まるシーンを対象にした。静止から最初の一歩へ移る動作、走行、方向転換、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_walk_start_clearance.py)は、Blenderで `-b --python-exit-code 2 --python build_vroid_walk_start_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha17 VRM](nagi-vroid-v01-alpha17.vrm)。歩行生成は[alpha18と同じコマンド](nagi-vroid-v01-alpha18.md)に、下記のSHA-256を `--source-sha` で指定する。[計測スクリプト](verify_vroid_motion_clearance.py)で保存したシーンを再検証できる。

VRMのSHA-256は `284bc53aa636346e87616223ec9de46a3a999dfb5898ee31a8f745aa6d1a6aa6`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

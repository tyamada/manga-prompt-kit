# 瀬尾凪 v01-alpha13 首の傾き検証

[交差フレームの比較](nagi-vroid-v01-alpha13-roll-test.png) · [姿勢の比較](nagi-vroid-v01-alpha13-roll-poses.png) · [計測JSON](nagi-vroid-v01-alpha13-roll-test.json) · [同角度で反対側の再生シーン](nagi-vroid-v01-alpha13-opposite11-motion.blend) · [前回と同じ側22度の再生シーン](nagi-vroid-v01-alpha13-same22-motion.blend) · [反対側22度の再生シーン](nagi-vroid-v01-alpha13-opposite22-motion.blend)

[alpha12のVRM 1.0](nagi-vroid-v01-alpha12.vrm)を、ダウンロード版Blender 5.3.0とVRM Add-on for Blender 4.10.5で読み込んだ。前回の頭8度・首3度を基準に、反対側への同角度、左右それぞれ1.5倍と2倍を測った。角度の合計は頭と首の設定値の絶対値の和。表情・目線、傾け始め、折り返し、通常へ戻るまでの時間は前回と同じ。条件ごとに新規読み込みし、Spring Boneを60 Hzで焼き込んだシーンを開き直し、全145フレームで評価済みメッシュの三角形交差を計測した。

### 後ろ髪とブラウス

| 頭＋首の設定 | 前回と同じ側 | 反対側 | 反対側の最大交差三角形ペア数 |
| --- | ---: | ---: | ---: |
| 8°＋3°（計11°） | 0/145 | 65/145 | 46 |
| 12°＋4.5°（計16.5°） | 0/145 | 68/145 | 64 |
| 16°＋6°（計22°） | 0/145 | 71/145 | 86 |

前回と同じ側では3条件とも交差0を確認した。反対側では同角度から交差が起き、検証した範囲では傾きが大きくなるにつれて交差フレーム数と最大交差数が増えた。姿勢比較には交差が最大となったフレームを使い、交差0の条件は84フレーム目を表示した。反対側の3条件とも、最大交差フレームの後ろ髪の交差頂点はすべて短い毛束の中段ボーン `J_Sec_Hair2_12` が最大ウェイトだった。開き直した各シーンで、84フレーム目の頭と首の回転方向・角度も照合した。

胸元の毛束とブラウスは、前回と同じ側の16.5°・22°と、反対側の3条件で交差した。反対側11°では胸元の毛束とスカートも4フレーム交差した。後ろ髪とスカートは全条件で交差0。計測JSONに4組の全条件と交差フレームを収録した。

### 再生成

[動作生成スクリプト](build_vroid_expression_motion.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_expression_motion.py -- 入力.vrm 出力フォルダ --roll-scale -1 --output-stem nagi-vroid-v01-alpha13-opposite11 --no-render` と実行する。尺度は前回と同じ方向が正、反対側が負で、大きさは1、1.5、2。再計測は `-b 入力.blend --python-exit-code 2 --python verify_vroid_motion_clearance.py -- 出力.json` と指定する。[計測スクリプト](verify_vroid_motion_clearance.py)

今回はalpha12 VRMの検証。腕・胴を同時に動かす場合、22度を超える傾き、配信アプリでの動作は未確認。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。[出典と利用条件](README.md)

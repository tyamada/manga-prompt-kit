# 瀬尾凪 VRoid Studio版 v01-alpha24 静止から歩行を経て再び静止

[使用したVRM 1.0（alpha22）](nagi-vroid-v01-alpha22.vrm) · [動作の外観](nagi-vroid-v01-alpha24-motion-poses.png) · [全10条件の計測JSON](nagi-vroid-v01-alpha24-motion-test.json) · [左足始動](nagi-vroid-v01-alpha24-left-positive22.blend) · [右足始動](nagi-vroid-v01-alpha24-right-negative22.blend)

[alpha22の歩き出し](nagi-vroid-v01-alpha22.md)と[alpha23の停止](nagi-vroid-v01-alpha23.md)を1本のBlenderアクションにまとめた。60 fpsで、静止から荷重移動、最初の振り出し、約0.70 m/sの直進歩行2周期、同じ足での制動、反対足の引き寄せ、再静止までを連続して焼き付けた。髪と裾のSpring Boneも初期静止から最終フレームまで同じ計算を引き継いだ。首の傾きは荷重移動から立ち上げ、歩行および停止後まで維持した。

## Blender検証

Blender 5.3.0とVRM Add-on for Blender 4.10.5を使用。保存したシーンを開き直して、右足・左足始動それぞれの首の傾きなし・左右16.5°・左右22°の全273フレームを検査した。主要フレームは、最初の振り出し39、最初の接地63、制動足接地195、両足接地229、再静止231、揺れ収束の確認273。左右各1条件では、時刻をそろえたalpha23と今回のシーンで、歩行開始・制動・再静止前後の計8フレームのリグ位置と全ボーンの姿勢が一致した。

裾の値は、初期静止時の裾の最低点から50 mm以内の頂点について、腰に対する上方変位の95パーセンタイルを毎フレーム求め、各区間で最大だった値。区間は歩き出し1〜63、歩行64〜194、制動195〜230、再静止231〜273。髪の欄は胸元の毛束・後ろ髪とブラウス・スカートの4組の交差検出フレーム数を合算した。腿の欄は腿周辺の肌とスカートの交差検出フレーム数。交差検査は全区間を対象にした。

| 始動足 | 首の角度 | 歩き出し | 歩行 | 制動 | 再静止 | 髪・衣装の交差 | 腿・スカートの交差 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 左足 | -22° | 76.5 mm | 73.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左足 | -16.5° | 76.5 mm | 73.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左足 | 0° | 76.5 mm | 73.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左足 | +16.5° | 76.5 mm | 73.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左足 | +22° | 76.5 mm | 73.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 右足 | -22° | 78.5 mm | 73.4 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右足 | -16.5° | 78.5 mm | 73.4 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右足 | 0° | 78.5 mm | 73.4 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右足 | +16.5° | 78.5 mm | 73.4 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右足 | +22° | 78.5 mm | 73.4 mm | 69.2 mm | 8.8 mm | 0 | 0 |

検証範囲は平地での直進。走行、急停止、方向転換、段差、配信アプリ内の動作は未確認。

## 再生成と出典

[build_vroid_walking_motion.py](build_vroid_walking_motion.py) をBlenderでバックグラウンド実行し、`-- 入力.vrm 出力.blend --source-sha 9dc41547a1be2428f3f6c6721fe0c004d7e6a4899ec31a52deb6f190f284a5c8 --from-stand --to-stand --lead-foot left --tilt=22` を渡す。右足始動は `--lead-foot right`。裾の再計測は [measure_vroid_skirt.py](measure_vroid_skirt.py)、髪の再計測は [verify_vroid_motion_clearance.py](verify_vroid_motion_clearance.py) に、それぞれ `-- 出力.json` を渡す。

VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

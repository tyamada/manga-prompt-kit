# 瀬尾凪 VRoid Studio版 v01-alpha25 方向転換を含む歩行

[使用したVRM 1.0（alpha22）](nagi-vroid-v01-alpha22.vrm) · [動作の外観](nagi-vroid-v01-alpha25-motion-poses.png) · [全10条件の計測JSON](nagi-vroid-v01-alpha25-motion-test.json) · [左折シーン](nagi-vroid-v01-alpha25-left-positive22.blend) · [右折シーン](nagi-vroid-v01-alpha25-right-negative22.blend) · [交差が出た右折・首0°](nagi-vroid-v01-alpha25-right-neutral.blend)

[alpha24の連続歩行](nagi-vroid-v01-alpha24.md)の歩行区間に、平地で進行方向を45°変える動作を加えた。右足始動で右折、左足始動で左折を検証した。進路に沿って腰の位置と体の向きが徐々に変わり、接地中の足は接地位置と向きを固定する。転換後は新しい進路を短く直進し、制動足の接地から反対足をそろえて再静止する。髪と裾のSpring Boneは、最初の静止から停止後まで連続して焼き付けた。

## Blender検証

Blender 5.3.0とVRM Add-on for Blender 4.10.5を使用。保存したシーンを開き直し、右折・左折それぞれの首の傾きなし・左右16.5°・左右22°、計10条件で各273フレームを検査した。首の傾きは荷重移動中に立ち上げて停止後まで維持した。進路転換は78〜157フレーム、制動足の接地は195フレーム、両足接地は229フレーム、再静止は231フレーム。各シーンのアーマチュアと足ボーンを評価し、進行方向の変化と接地中の足のずれを確認した。

裾は初期静止時の裾の最低点から50 mm以内の頂点について、腰に対する上方変位の95パーセンタイルを毎フレーム求め、各区間で最大だった値を記録した。歩き出しは1〜63、転換は78〜157、制動は195〜230、再静止は231〜273フレーム。直進区間の値と各フレームの進路、足首の位置・交差結果はJSONに収録した。髪の欄は胸元の毛束・後ろ髪とブラウス・スカートの4組の交差を検出したフレーム数の合計。腿の欄は腿周辺の肌とスカートの交差を検出したフレーム数。交差検査は全区間を対象にした。

| 転換 | 首の角度 | 歩き出し | 転換中 | 制動 | 再静止 | 髪・衣装の交差 | 腿・スカートの交差 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 右45° | -22° | 78.5 mm | 73.2 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右45° | -16.5° | 78.5 mm | 73.2 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右45° | 0° | 78.5 mm | 73.2 mm | 69.2 mm | 8.8 mm | 12 | 0 |
| 右45° | +16.5° | 78.5 mm | 73.2 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 右45° | +22° | 78.5 mm | 73.2 mm | 69.2 mm | 8.8 mm | 0 | 0 |
| 左45° | -22° | 76.5 mm | 74.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左45° | -16.5° | 76.5 mm | 74.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左45° | 0° | 76.5 mm | 74.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左45° | +16.5° | 76.5 mm | 74.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |
| 左45° | +22° | 76.5 mm | 74.4 mm | 68.1 mm | 8.6 mm | 0 | 0 |

接地が続く隣接フレーム間で、足首の最大移動は 0.0008 mm、足の最大回転は 0.00002°。

- `right-neutral` の `rear/blouse` は、124〜135フレームのうち12フレームで交差。三角形の交差ペア数は最大122。


検証範囲は平地の45°転換。走行、急旋回、段差、配信アプリ内での動作は未確認。

## 再生成と出典

[build_vroid_walking_motion.py](build_vroid_walking_motion.py) をBlenderでバックグラウンド実行し、`-- 入力.vrm 出力.blend --source-sha 9dc41547a1be2428f3f6c6721fe0c004d7e6a4899ec31a52deb6f190f284a5c8 --from-stand --to-stand --lead-foot left --turn-degrees=45 --tilt=22` を渡す。右折は `--lead-foot right --turn-degrees=-45`。裾の再計測は [measure_vroid_skirt.py](measure_vroid_skirt.py)、髪の再計測は [verify_vroid_motion_clearance.py](verify_vroid_motion_clearance.py) に、それぞれ `-- 出力.json` を渡す。

VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

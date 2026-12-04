# 瀬尾凪 VRoid Studio版 v01-alpha22

[VRM 1.0](nagi-vroid-v01-alpha22.vrm) · [外観比較](nagi-vroid-v01-alpha22-comparison.png) · [裾の計測結果](nagi-vroid-v01-alpha22-start-test.png) · [全10条件の計測JSON](nagi-vroid-v01-alpha22-start-test.json) · [左足始動の再生シーン](nagi-vroid-v01-alpha22-left-opposite22.blend) · [右足始動の再生シーン](nagi-vroid-v01-alpha22-right-opposite22.blend)

[alpha20の左足始動](nagi-vroid-v01-alpha20.md)と[alpha21の右足始動](nagi-vroid-v01-alpha21.md)で見えた前裾の持ち上がりを調整した。前側の裾では、脚に追従するウェイトを最大32%腰へ移し、腿との余裕を確保するため前側を最大30 mm前方へ広げた。左右の前・脇のスカート用Spring Boneの減衰を0.55に設定した。裾以外へつながる部分では、ウェイトと形状の変化を滑らかにした。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、左足と右足からの歩き出しをそれぞれ首の傾きなし・左右16.5°・左右22°で再現した。歩行速度、足の接地、首の角度とタイミングは前版の条件を使った。保存した各シーンを開き直し、261フレームすべてで、胸元の毛束・後ろ髪とブラウス・スカート、スカートと腿周辺の肌のメッシュ交差を計測した。

裾の指標は、静止時に裾の最低点から50 mm以内にある頂点について、腰に対する上方の変位の95パーセンタイルを求め、最初の接地までの1〜63フレームでその最大値を採った。比較画像は両始動の反対側22°で、振り出しの53フレーム目と歩行中の89フレーム目。

| 始動 | 最初の一歩での裾の持ち上がり | 261フレーム全体での裾の持ち上がり |
| --- | ---: | ---: |
| 左足 | 123.7 → 76.5 mm | 133.7 → 76.5 mm |
| 右足 | 126.2 → 78.5 mm | 133.6 → 78.5 mm |

表は始動ごとに首の傾き5条件の最大値。全10条件・各261フレームで、胸元の毛束・後ろ髪とブラウス・スカートの交差は0。腿周辺の肌メッシュ（静止時に高さ1.055 m未満の三角形）とスカートの交差も0だった。

今回の範囲は平地の歩き出しと直進。走行、方向転換、段差、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_skirt_hem_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_skirt_hem_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha19 VRM](nagi-vroid-v01-alpha19.vrm)。歩行シーンは[alpha21の手順](nagi-vroid-v01-alpha21.md)に従い、下記のSHA-256を指定し、`--lead-foot` に `left` または `right` を指定する。裾の再計測は `-b 入力.blend --python-exit-code 2 --python measure_vroid_skirt.py -- 出力.json`。[裾計測スクリプト](measure_vroid_skirt.py) · [髪の交差計測スクリプト](verify_vroid_motion_clearance.py)

VRMのSHA-256は `9dc41547a1be2428f3f6c6721fe0c004d7e6a4899ec31a52deb6f190f284a5c8`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。[出典と利用条件](README.md)

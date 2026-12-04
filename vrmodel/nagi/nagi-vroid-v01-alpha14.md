# 瀬尾凪 VRoid Studio版 v01-alpha14

[VRM 1.0](nagi-vroid-v01-alpha14.vrm) · [反対側22°のBlender再生シーン](nagi-vroid-v01-alpha14-opposite22-motion.blend) · [肩まわりの外観比較](nagi-vroid-v01-alpha14-comparison.png) · [交差フレーム比較](nagi-vroid-v01-alpha14-roll-test.png) · [全6条件の計測JSON](nagi-vroid-v01-alpha14-roll-test.json)

[前回の6条件](nagi-vroid-v01-alpha13.md)で反対側に傾けた際、ブラウスとの交差は短い後ろ髪の毛束12の中段に集中した。肩にかかる部分を最大38 mm上、12 mm外側、12 mm後方へ寄せ、周囲へ滑らかにつないだ。法線と髪ボーンの基準姿勢を調整に合わせた。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5を使用。角度、タイミング、表情、目線を前回に合わせ、条件ごとに新規読み込みしてSpring Boneを60 Hzで焼き込んだ。再生シーンを開き直し、各145フレームの評価済みメッシュで交差を測った。角度は頭と首の設定値の絶対値の和。

| 頭＋首の傾き | 前回と同じ側 | 反対側 | 反対側の最大交差三角形ペア数 |
| --- | ---: | ---: | ---: |
| 8°＋3°（計11°） | 0 → 0 / 145 | 65 → 0 / 145 | 46 → 0 |
| 12°＋4.5°（計16.5°） | 0 → 0 / 145 | 68 → 0 / 145 | 64 → 0 |
| 16°＋6°（計22°） | 0 → 0 / 145 | 71 → 0 / 145 | 86 → 0 |

数字は後ろ髪とブラウスが交差したフレーム数。反対側22°は前回の最大交差フレーム83と、傾きを保った110フレームで外観を比較した。

毛束12のスキンウェイトを持つ頂点に調整を限定し、ウェイトの割合に応じて変形を補間した。基準位置が変わったボーンは毛束12の4本。表情、材質、Spring Boneの設定はalpha12と一致する。従来の生成手順でalpha12を再生成し、SHA-256が一致することも確認した。

後ろ髪とスカートは全6条件で交差0。胸元の毛束と衣装の交差は前回と同じフレーム数で、今回の後ろ髪の調整後も残っている。左右15°の頭振りでは121ステップすべてで4組の交差が0だった。22°を超える傾き、腕・胴を同時に動かす場合、配信アプリでの動作は未確認。

## 再生成と出典

[VRM生成スクリプト](build_vroid_opposite_shoulder_clearance.py)をBlenderで `-b --python-exit-code 2 --python build_vroid_opposite_shoulder_clearance.py -- 入力.vrm 出力.vrm` と実行する。入力は[alpha12 VRM](nagi-vroid-v01-alpha12.vrm)。[動作の再生成・計測手順](nagi-vroid-v01-alpha13.md)と同じ尺度 ±1、±1.5、±2 で検証できる。

VRMのSHA-256は `a4bb7e97b701a469713db190d7bc034bff2cd2b7a32b878aa330e362dafed718`。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

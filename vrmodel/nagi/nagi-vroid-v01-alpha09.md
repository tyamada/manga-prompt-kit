# 瀬尾凪 VRoid Studio版 v01-alpha09

[VRM 1.0](nagi-vroid-v01-alpha09.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha09-review.blend) · [全身4方向](nagi-vroid-v01-alpha09-views.png) · [採用プロフィールの6表情](nagi-vroid-v01-alpha09-expressions.png) · [新規3表情と5母音・閉眼](nagi-vroid-v01-alpha09-vowels.png) · [既存3表情と5母音・閉眼](nagi-vroid-v01-alpha09-existing-vowels.png) · [半目・閉眼・困り顔](nagi-vroid-v01-alpha09-blink.png) · [検証条件](nagi-vroid-v01-alpha09-verification.json)

[採用プロフィールの制作記録](../../examples/published/nagi-profile/README.md)に合わせて、通常・笑顔・驚きに「興味」・「真剣」・「疑問」を加えた。興味では片眉と口角を控えめに上げ、真剣では眉頭を寄せて口を閉じ、疑問では興味とは反対側の眉を上げて口をわずかに開けた。非対称な眉にはVRoidの驚き眉の頂点差分を左右で配分した。採用資料の興味にある横目と疑問にある首の傾きは、この表情プリセットでは独立した視線・ポーズ操作に委ねる。前髪がかかる角度では眉の変化が読み取りにくい。

VRMには `nagiInterest`、`nagiSerious`、`nagiQuestioning` をカスタム表情として登録した。既存の表情・材質・髪と衣装の形状・Spring Bone設定がalpha08と一致することを確認した。編集用ファイルは[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。追加表情は書き出し後のVRMに実装した。

## Blender検証

Blender 5.3.0とVRM Add-on for Blender 4.10.5でVRM 1.0を読み込んだ。全身を正面・35度の斜め・横・背面から、6表情を正面と30度の斜めから描画した。困り顔・半目・閉眼・単独の5母音も正面で描画した。

笑顔・驚き・困り顔は重み0.65、新規3表情は重み1.0で、5母音をそれぞれ重み0.85で加算した。各組み合わせを閉眼なしと閉眼1.0で描画し、合計60条件の静止画を目視で比較した。閉眼時に虹彩の露出は見えず、各母音の形は見分けられた。「疑問」では口を開く表情が母音に加わり、特に「あ」「お」の開口がやや大きくなる。VRMランタイムでの表情合成、実音声同期、視線や首振りを同時に行う場合は未確認。髪揺れの計測条件と結果は[alpha08の制作記録](nagi-vroid-v01-alpha08.md)を参照。

## 再生成と出典

[生成スクリプト](build_vroid_profile_expressions.py)は `python build_vroid_profile_expressions.py 入力.vrm 出力.vrm` で実行する。入力は[alpha08 VRM](nagi-vroid-v01-alpha08.vrm)。[描画スクリプト](verify_vroid_profile_expressions.py)はVRM Add-onを有効にしたBlenderで `-b --python-exit-code 2 --python verify_vroid_profile_expressions.py -- 入力.vrm 出力フォルダ` と指定する。SHA-256は `7c83817355092ce8b5476f80920a3f5d6b88117287434f1f119d10232e99d420`。

原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

# 瀬尾凪 VRoid Studio版 v01-alpha10 動作確認

[再生用Blenderシーン](nagi-vroid-v01-alpha10-motion.blend) · [正面と斜めの比較](nagi-vroid-v01-alpha10-motion.png) · [検証条件](nagi-vroid-v01-alpha10-verification.json)

[採用プロフィール](../../examples/published/nagi-profile/README.md)の「興味」にある横目と「疑問」にある首の傾きを、alpha09の表情に合わせた。興味では両目を水平に11度振る。疑問では頭を8度、首を3度同じ側に傾け、「お」と閉眼を順に重ねる。表情と発話はアドオンが読み込んだシェイプキーに記録した。

## Blender検証

Blender 5.3.0 と VRM Add-on for Blender 4.10.5で、VRMを読み込んで60 fps・145フレームの確認シーンを作成した。Spring Boneを1/60秒刻みで計算し、髪の回転をフレームごとに記録した。Blenderのタイムラインに表情・閉眼・母音の位置をマーカーで示した。ファイルを開くと29フレーム目の「興味」を表示する。

| フレーム | 内容 |
| --- | --- |
| 1 | 通常 |
| 29・39 | 興味と横目・横目のまま閉眼 |
| 63 | 真剣 |
| 84・94・101 | 疑問と首の傾き・母音「お」・母音「お」と閉眼 |
| 145 | 通常へ戻る |

正面と30度の斜めから、主に横目・首の傾き・閉眼と口元を比較した。閉眼時に虹彩が描画に残る箇所は見えず、疑問で首を傾けたまま「お」の丸い口形を確認した。比較した顔まわりでは、大きな髪の突き抜けは見えなかった。保存したシーンを再読み込みし、指定フレームの回転角、閉眼、母音の重みを照合した。全フレームのメッシュ交差計測、実音声同期、配信アプリでの挙動は未確認。

## 再生成と出典

[生成スクリプト](build_vroid_expression_motion.py)はVRM Add-onを有効にしたBlenderで `-b --python-exit-code 2 --python build_vroid_expression_motion.py -- 入力.vrm 出力フォルダ` と指定する。入力は[alpha09 VRM 1.0](nagi-vroid-v01-alpha09.vrm)。動作は今回のBlenderシーンに収録した。VRoid Studioの編集元は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。

原案・設定画 © こまいろ日和／校内くらし試作部（CC BY 4.0）。モデル素材はVRoid Studioの付属素体・プリセット。Live2D素材は使用していない。[出典と利用条件](README.md)

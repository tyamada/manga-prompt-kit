# 瀬尾凪 VRoid Studio版 v01-alpha07

[VRM 1.0](nagi-vroid-v01-alpha07.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha07-review.blend) · [全身4方向の前後比較](nagi-vroid-v01-alpha07-comparison.png) · [顔まわりと閉眼](nagi-vroid-v01-alpha07-face-review.png)

後ろ髪の内側を肩と襟から離し、毛先が腰にかかる長さを保った。変形に合わせて髪の法線、揺れボーンの静止位置と逆バインド行列を補正した。静止時のスキン変換行列の最大差は約2.4×10⁻⁷。胸元の毛束と従来の表情バインド、ヒューマノイド、Spring Boneの設定は前版と一致した。

## Blender検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 で読み込み、全身4方向、正面の表情・発話25条件、左右35度で通常・閉眼と「あ」の4条件を描画した。目視した正面・斜めの閉眼画像で虹彩の露出は見えなかった。

腕を63度下ろし、頭を正面と左右15度に向けた静止姿勢で、後ろ髪とブラウスの交差三角形ペアは108・178・206からすべて0になった。同じ腕のポーズで頭を左右15度まで正弦波状に回し、アドオンのSpring Bone計算を60 Hzで121ステップ進めた。

| 計測 | alpha06 | alpha07 |
| --- | ---: | ---: |
| 後ろ髪とブラウスの交差があったステップ | 121 / 121 | 46 / 121 |
| 1ステップの最大交差三角形ペア | 200 | 10 |
| 胸元の毛束とブラウス・スカートの交差ステップ | 0 | 0 |
| 後ろ髪とスカートの交差ステップ | 0 | 0 |

残る交差は襟の近くに集中した。大きい首振りや腕・胴を同時に動かす場合、配信アプリでの揺れと実音声同期は未確認。[検証スクリプト](verify_hair_clearance.py)はBlender確認シーンをバックグラウンドで開き、`--python verify_hair_clearance.py` で実行する。

今回の変更はVRMとBlender確認シーンに反映した。編集用は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。[採用プロフィールの制作記録](../../examples/published/nagi-profile/README.md) · [出典と利用条件](README.md)。Live2D素材は使用していない。

[再生成スクリプト](build_vroid_hair_clearance.py)は[alpha06 VRM](nagi-vroid-v01-alpha06.vrm)を入力に、Blenderのバックグラウンド実行で `--python build_vroid_hair_clearance.py -- 入力.vrm 出力.vrm` と指定する。[共通の髪変形処理](build_vroid_rear_hair.py)を使用。SHA-256は `f38f26147b38ee5299b49c5413acd67dcd290011bc3f83123fde3a6140c2c1a7`。

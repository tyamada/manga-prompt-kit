# 瀬尾凪 VRoid Studio版 v01-alpha03

[VRM 1.0](nagi-vroid-v01-alpha03.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha03-review.blend) · [全身4方向の前後比較](nagi-vroid-v01-alpha03-comparison.png) · [顔と5母音](nagi-vroid-v01-alpha03-expressions.png) · [表情の重ね合わせ](nagi-vroid-v01-alpha03-combinations.png)

採用プロフィールを参照して後ろ髪の最下端を約16.9 cm伸ばし、腰からスカート上部にかかる長さにした。伸ばした毛先を背中側へ少し離し、髪の光沢を金茶から青紫に調整した。髪メッシュの法線と髪揺れボーンの位置、逆バインド行列も補正した。元の表情バインドとSpring Boneの設定は前版と一致する。全スキンの静止時変換行列の最大差は約2.4×10⁻⁷。

## Blender検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 で読み込み、前版と同じカメラ、照明、腕の角度で全身4方向と表情・発話の25条件を描画した。正面の閉眼と5母音の重ね合わせで虹彩の露出は見えなかった。

頭の向きの影響は、腕を63度下ろしたポーズで頭を正面、左15度、右15度に向け、髪と衣装の評価済みメッシュから交差面ペアを数えた。スカートとの交差は3姿勢とも0。ブラウスとの交差は正面108、左178、右206。前版は順に54、297、295。正面では交差が増え、左右を向いた姿勢では減った。これは布と髪の形状の静止検査で、Spring Boneの動的挙動、動作中の干渉、実音声同期は未確認。

採用画との差として、前髪の分け方と耳横の外はね、胸元に落ちる長い毛束、閉じ口の控えめな笑顔が残る。編集用 [alpha01 VROID](nagi-vroid-v01-alpha01.vroid) からの髪と衣装の改訂はVRMとBlender確認シーンに反映した。出典は[採用プロフィール制作記録](../../examples/published/nagi-profile/README.md)、素材と利用条件は[初版の制作記録](README.md)。Live2D素材は使用していない。

[再生成スクリプト](build_vroid_rear_hair.py)は[alpha02 VRM](nagi-vroid-v01-alpha02.vrm)を入力にして、Blenderのバックグラウンド実行で `--python build_vroid_rear_hair.py -- 入力.vrm 出力.vrm` と指定する。SHA-256 は `ec5691a38f6c875473f0355979fc27e8014ed8c6478b8eeb937814c1e0426377`。

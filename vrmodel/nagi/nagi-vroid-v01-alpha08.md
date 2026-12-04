# 瀬尾凪 VRoid Studio版 v01-alpha08

[VRM 1.0](nagi-vroid-v01-alpha08.vrm) · [頭振りを再生できるBlender確認シーン](nagi-vroid-v01-alpha08-review.blend) · [髪揺れの4コマ](nagi-vroid-v01-alpha08-motion.png)

前版で襟と交差した三角形のスキンウェイトを調べ、左右の短い毛束 `10`・`12` に絞り込んだ。該当する2チェーンの剛性を2.4、減衰を0.84にし、襟に寄る動きを抑えた。ファイル比較では、版番号とこの2チェーンの設定だけが変わった。モデルの形状、テクスチャ、表情などの埋め込みバイナリは前版と一致した。

## Blender検証

Blender 5.3.0 と VRM Add-on 4.10.5で読み込み、腕を下ろした姿勢で頭を左右へ1往復させ、Spring Boneを60 Hzで121ステップ計算した。左右15度の条件で、後ろ髪とブラウスが交差したステップは前版の46から0になった。胸元の毛束と衣装、後ろ髪とスカートの交差も0。左右25度では後ろ髪とブラウスが59ステップ、胸元の毛束とブラウスが9ステップ交差した。腕や胴を同時に動かす場合、配信アプリでの揺れ、実音声同期は未確認。

Blender確認シーンには左右15度の計算結果をフレーム1〜121に記録した。タイムラインから再生・スクラブできる。交差検証には[前版の計測スクリプト](verify_hair_clearance.py)と同じ条件を使った。外観と表情の静止画は[alpha07の制作記録](nagi-vroid-v01-alpha07.md)を参照。

[再生成スクリプト](build_vroid_collar_spring.py)は[alpha07 VRM](nagi-vroid-v01-alpha07.vrm)を入力に、Blenderのバックグラウンド実行で `--python build_vroid_collar_spring.py -- 入力.vrm 出力.vrm` と指定する。SHA-256は `2b90abb2fb77652b805c7bf7a8d9e0c40568b295e614be5f615f5528eba3c30c`。編集用は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。[出典と利用条件](README.md)。Live2D素材は使用していない。

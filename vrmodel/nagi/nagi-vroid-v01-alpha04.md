# 瀬尾凪 VRoid Studio版 v01-alpha04

[VRM 1.0](nagi-vroid-v01-alpha04.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha04-review.blend) · [表情の前後比較](nagi-vroid-v01-alpha04-comparison.png) · [5母音と閉眼の組み合わせ](nagi-vroid-v01-alpha04-vowels.png)

採用プロフィールのほほえみと意外の表情を参照した。VRMの `happy` は口角を少し持ち上げ、目を開けた閉じ口の笑顔にした。 `surprised` は眉を上げ、目と口を小さく開く。笑顔や驚きに母音を重ねやすくするため、両表情の口元を個別のモーフへ分けた。標準の表情名で呼び出せる。

## Blender検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 で読み込み、全身4方向と顔の45条件を描画した。顔は前版と同じカメラと照明。通常、笑顔、驚き、困り顔、半目、閉眼、5母音、およびそれらの重ね合わせを確認した。笑顔・驚きに「あ」を重ねた際の開口は前版より小さい。最大強度の笑顔・驚きそれぞれに5母音を重ね、さらに閉眼を加えた計20条件では、閉眼時に虹彩が露出せず、口の形を母音ごとに見分けられた。笑顔と通常の差は小さく、驚きの眉は前髪に一部隠れる。検査は正面静止画でのモーフ加算。実音声同期と動作中の表情遷移は未確認。

ファイルの差分は版番号と `happy`、`surprised` のモーフ割り当て。埋め込みバイナリは前版と一致する。再生成時の SHA-256 は `ddaec23153b35a96ee10c17ef2c02891d211722041a4531492a7b73d6d70ecd6`。[再生成スクリプト](build_vroid_subtle_expressions.py)に[alpha03 VRM](nagi-vroid-v01-alpha03.vrm)のパスと出力先を引数で指定する。

表情の調整はVRMとBlender確認シーンに反映した。[編集用 alpha01 VROID](nagi-vroid-v01-alpha01.vroid) · [前版の髪と衣装の検証](nagi-vroid-v01-alpha03.md) · [採用プロフィールの制作記録](../../examples/published/nagi-profile/README.md) · [出典と利用条件](README.md)。Live2D素材は使用していない。

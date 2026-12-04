# 瀬尾凪 VRoid Studio版 v01-alpha05

[VRM 1.0](nagi-vroid-v01-alpha05.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha05-review.blend) · [正面・斜めの顔まわり比較](nagi-vroid-v01-alpha05-comparison.png) · [全身4方向](nagi-vroid-v01-alpha05-views.png)

採用プロフィールに合わせ、中央に集まっていた前髪を正面から見て左へ流し、毛先を持ち上げた。耳横で外へ跳ねる短い束も内側に寄せた。髪頂点の最大移動量は約4.2 cm。前髪の根元から毛先まで連続する変形にし、髪の法線と追従ボーンの静止位置も補正した。全毛髪頂点で変形のヤコビアン行列式は正。静止時のスキン変換行列の最大差は約1.2×10⁻⁷で、表情バインドとSpring Boneの設定は前版と一致した。

## Blender検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 で読み込み、全身4方向、正面の表情・発話25条件、左右35度で通常・閉眼と「あ」の4条件を描画した。顔まわり比較は前版の正面と今回の正面・左右斜めを同じ照明・倍率で並べた。正面・斜めの確認画像で、閉眼と「あ」を重ねても虹彩の露出は見えなかった。

斜めからは前髪が片側の虹彩の一部に重なる。胸元まで落ちる独立した毛束や、頭頂の細かな分け目には採用画との差が残る。髪揺れの動的挙動と実音声同期は未確認。調整はVRMとBlender確認シーンに反映し、編集用は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。[採用プロフィールの制作記録](../../examples/published/nagi-profile/README.md) · [出典と利用条件](README.md)。Live2D素材は使用していない。

[再生成スクリプト](build_vroid_bangs.py)は[alpha04 VRM](nagi-vroid-v01-alpha04.vrm)を入力に、Blenderのバックグラウンド実行で `--python build_vroid_bangs.py -- 入力.vrm 出力.vrm` と指定する。共通化した[後ろ髪の処理](build_vroid_rear_hair.py)を使う。alpha03の再生成結果は従来のSHA-256と一致した。alpha05のSHA-256は `106d0004d2e210ab085e1bdee66faa340ef1c37eae8946bab4eaafa98dcabcc8`。

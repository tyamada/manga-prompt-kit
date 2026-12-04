# 瀬尾凪 VRoid Studio版 v01-alpha02

[VRM 1.0](nagi-vroid-v01-alpha02.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha02-review.blend) · [全身4方向の前後比較](nagi-vroid-v01-alpha02-comparison.png) · [顔と5母音](nagi-vroid-v01-alpha02-expressions.png) · [表情の重ね合わせ](nagi-vroid-v01-alpha02-combinations.png)

採用プロフィールに合わせて、リボンを青緑、スカートと膝下ソックスを濃紺に調整した。スカートは裾の白線を消し、既存のプリーツの陰影を残した。ブラウスの下部を腰に向けて短く絞り、スカートの内側に収めた。既存のMToon材質を使い、袖の下側と身頃の側面に青紫の面影が出る。

こよみの後続版と同じ手順で、VRoid Studioから出力した [alpha01 VRM](nagi-vroid-v01-alpha01.vrm) にメッシュとテクスチャの調整を加えた。編集用は [alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。alpha02の衣装差分はVRMとBlender確認シーンに入っている。[再生成スクリプト](build_vroid_uniform.py)は、Blenderのバックグラウンド実行で `--python build_vroid_uniform.py -- 入力.vrm 出力.vrm` と指定して使う。再生成結果のSHA-256は `1bda57df9b2b6eaf4f0b0ee08efb00f860d27360d86f5069616d3ceefc10911e`。

## 検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 でVRM 1.0を読み込み、前版と同じカメラ、照明、腕の角度で描画した。前版のようなスカートの裾付近への突き抜けは、正面・斜め・側面・背面の静止画で見られなかった。全身4方向と、表情・発音の25条件を再描画した。閉眼と母音を重ねても正面から虹彩の露出は見えない。笑顔と驚きに「あ」を重ねた際の大きな開口は前版から残る。ファイル比較では表情バインド、スキン、ヒューマノイド、Spring Boneの設定が一致した。

採用画との差は前髪の分け方、後ろ髪の長さと光沢、表情の強さ。衣装の動作時の干渉、表情遷移と実音声同期は未確認。出典と利用条件は[前版の制作記録](README.md)を参照。今回もLive2D素材は使用していない。

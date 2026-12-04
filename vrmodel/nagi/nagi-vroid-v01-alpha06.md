# 瀬尾凪 VRoid Studio版 v01-alpha06

[VRM 1.0](nagi-vroid-v01-alpha06.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha06-review.blend) · [全身4方向の前後比較](nagi-vroid-v01-alpha06-comparison.png) · [顔まわりと閉眼](nagi-vroid-v01-alpha06-face-review.png)

採用プロフィールに合わせ、こめかみからブラウスの前を通り、ウエスト付近まで届く左右の毛束を追加した。既存の髪と同じテクスチャとMToon材質をベースに、毛束の根元を細くして既存の髪に重ね、毛先には左右でわずかに長さの差をつけた。片側4ノードの髪揺れチェーンを組み込み、既存の頭・首・胸などのコライダーを参照させた。追加は1,280三角形と髪揺れチェーン2本。既存メッシュのバイナリ、表情バインド、ヒューマノイドと既存Spring Boneの設定は前版と一致した。

## Blender検証

ダウンロード版 Blender 5.3.0 と VRM Add-on 4.10.5 で読み込み、全身4方向、正面の表情・発話25条件、左右35度で通常・閉眼と「あ」の4条件を描画した。正面・斜めの確認画像で閉眼時の虹彩露出は見えなかった。頭を正面と左右15度に向けた静止姿勢では、追加した毛束とブラウス・スカートの交差面ペアは各0だった。

同アドオンのSpring Bone計算を60 Hzで121ステップ進め、頭を左右15度まで正弦波状に回した。追加したボーンの最大回転は約8.0度で、追加毛束とブラウス・スカートの交差は全ステップで0だった。腕は下ろした姿勢で固定した。姿勢と交差の計測は[検証スクリプト](verify_front_locks_spring.py)で再現できる。Blender確認シーンをバックグラウンドで開き、`--python verify_front_locks_spring.py` を指定する。

採用画との差は毛束の根元や細い束の分かれ方。背面の長い髪とブラウスの交差は前版から残る。配信アプリの揺れと実音声同期は未確認。今回の変更はVRMとBlender確認シーンに反映した。編集用は[alpha01 VROID](nagi-vroid-v01-alpha01.vroid)。[採用プロフィールの制作記録](../../examples/published/nagi-profile/README.md) · [出典と利用条件](README.md)。Live2D素材は使用していない。

[再生成スクリプト](build_vroid_front_locks.py)は[alpha05 VRM](nagi-vroid-v01-alpha05.vrm)を入力に、Blenderのバックグラウンド実行で `--python build_vroid_front_locks.py -- 入力.vrm 出力.vrm` と指定する。[共通のVRM読み書き処理](build_vroid_rear_hair.py)を使用。SHA-256は `77b75a65eb4fd1d4a1c7aea00b469972913b8b0ceb7a929c55d47f394e852236`。

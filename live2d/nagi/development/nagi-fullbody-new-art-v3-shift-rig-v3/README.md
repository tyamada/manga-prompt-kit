# 瀬尾凪 原画v3「左右の重心移動」モーション試作 v3

[「左右の重心移動」v2](../nagi-fullbody-new-art-v3-shift-rig-v2/)を残し、中央へ戻る1.50秒前後の両袖口と指先の輪郭を整えました。[重心移動02](../nagi-fullbody-new-art-v3/art/shift-02.png)と[重心移動03](../nagi-fullbody-new-art-v3/art/shift-03.png)の袖口と手を中間姿勢に位置合わせし、ひと続きの描線として表示しました。

- [同じ画角の通し比較動画（左v2・右v3、無音）](preview/shift-v2-v3-before-after.mp4)
- [1.50秒前後の袖口・指先の拡大比較](preview/shift-v2-v3-hands-detail.png) · [原画02・03と1.50秒の比較](preview/shift-v3-hands-art-reference.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-shift-rig-v3.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-shift-rig-v3.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-shift-rig-v3.model3.json)

Cubism Coreで全205フレームを照合しました。足の接地位置と裾の高さは全フレームでv2と一致し、3.10秒以降は開始時の待機画面と一致しました。CAN3の再読込を確認しました。Cubism EditorとVTube Studioの画面上での再生は未確認です。[検証記録](preview/shift-v3-verification.json)

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv3を生成します。
2. `python source/preview_shift_v3.py <作業フォルダー> <Cubismのappフォルダー>` でランタイムと比較資料を生成し、CMO3とCAN3を保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

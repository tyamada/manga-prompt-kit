# 瀬尾凪 原画v3「左右の重心移動」モーション試作 v2

[「左右の重心移動」v1](../nagi-fullbody-new-art-v3-shift-rig-v1/)を残し、2.03〜2.10秒を中心に、裾の中央より少し画面左に見える肌色の切れ込みを修正しました。[重心移動03](../nagi-fullbody-new-art-v3/art/shift-03.png)と[重心移動04](../nagi-fullbody-new-art-v3/art/shift-04.png)の裾を脚の隙間に合わせ、ひだの通常の小さな段を保ちながら布の色と不透明度を補いました。

- [同じ画角の通し比較動画（左v1・右v2、無音）](preview/shift-v1-v2-before-after.mp4)
- [切れ込みが見えていた前後の拡大](preview/shift-v1-v2-hem-detail.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-shift-rig-v2.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-shift-rig-v2.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-shift-rig-v2.model3.json)

2.033秒では、局所的に肌色が見え始める高さがY534からY541になりました。前後の基準原画の局所値はY542です。Cubism Coreで全205フレームを照合し、靴の位置と靴底の高さ、裾全体の高さ（Y542〜543）がv1と全フレームで一致することを確認しました。3.10秒以降は開始時の待機画面と一致しています。[検証記録](preview/shift-v2-verification.json)

CAN3の再読込とCoreでの描画を確認しました。Cubism EditorとVTube Studioの画面上での再生は未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv2を生成します。
2. `python source/preview_shift_v2.py <作業フォルダー> <Cubismのappフォルダー>` でランタイムと比較資料を生成し、CMO3とCAN3を保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

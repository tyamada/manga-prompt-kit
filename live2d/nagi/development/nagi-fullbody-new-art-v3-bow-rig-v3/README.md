# 瀬尾凪 原画v3「お礼」モーション試作 v3

[「お礼」v2](../nagi-fullbody-new-art-v3-bow-rig-v2/)を残し、0.17〜0.30秒と2.27〜2.35秒を中心に、左右の前腕袖を横切る線を修正しました。横線付近では、陰影の段に加えて布の不透明度も落ちていました。待機と「お礼01」「お礼04」の原画から袖の色と斜めのしわを手首の軌道に合わせて引き直し、袖の内側で布の不透明度を補いました。

- [頭を下げ始めてから待機に戻るまでのv2・v3比較（同じ画角・無音）](preview/bow-v2-v3-before-after.mp4)
- [該当箇所の拡大比較](preview/bow-v2-v3-sleeves.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-bow-rig-v3.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-bow-rig-v3.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-bow-rig-v3.model3.json)

Cubism Coreで0.00〜2.67秒の161フレームを照合しました。袖口と手は全フレームでv2と同じ表示で、裾の高さも各フレームで一致しました。共通画角で測った裾はY542〜546です。待機へ戻った画面は開始時と一致しました。[検証記録](preview/bow-v3-verification.json)

CAN3の再読込とCoreでの通し描画を確認しました。Cubism EditorとVTube Studioの画面上での再生は未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv3を生成します。
2. `python source/preview_v3.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` で、ランタイムと比較資料を生成し、CMO3・CAN3をこのフォルダーに保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

# 瀬尾凪 原画v3「お礼」モーション試作 v2

[お礼モーション試作 v1](../nagi-fullbody-new-art-v3-bow-rig-v1/)を残し、待機へ戻る途中の前腕袖の陰影を調整しました。2.13秒前後に暗く見える帯を、袖の上下の色から緩やかにつないでいます。変更は作画上の2.03〜2.33秒に限り、前腕袖の内側に重みを置いて、輪郭と細いしわを保ちました。

- [頭を下げ始めてから待機に戻るまでのv1・v2比較（同じ画角・無音）](preview/bow-v1-v2-before-after.mp4)
- [2.13秒前後の前腕袖の拡大比較](preview/bow-v1-v2-sleeves.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-bow-rig-v2.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-bow-rig-v2.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-bow-rig-v2.model3.json)

Cubism Coreで0.00〜2.67秒を60fpsで描画しました。前腕袖の対象範囲より下にある袖口・手・下半身の画素、モーションのキー、待機に戻った画面はv1と一致しています。拡大では袖の折り目に沿って陰影が残ります。[検証記録](preview/bow-v2-verification.json)

CAN3の再読込とCoreでの描画を確認しました。Cubism EditorとVTube Studioの画面上での再生は未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` で、v1と同じ形状から袖の色を調整したv2を生成します。
2. `python source/preview_v2.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` で、ランタイムと比較資料を生成し、CMO3・CAN3をこのフォルダーに保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

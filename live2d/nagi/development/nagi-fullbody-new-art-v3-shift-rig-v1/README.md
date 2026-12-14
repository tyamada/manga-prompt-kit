# 瀬尾凪 原画v3「左右の重心移動」モーション試作 v1

[現行の新規全身モデルv1](../nagi-fullbody-new-art-v1/)を保全し、[原画v3](../nagi-fullbody-new-art-v3/)の待機と「重心移動01〜04」を使った別モデルを作りました。各キーに原画の裾と脚を使用し、足裏を揃えたまま腰の横移動をつないでいます。

- [同じ画角の通し比較（左＝現行版、右＝修正版、無音）](preview/shift-before-after.mp4)
- [待機と4つの決め姿勢の裾・脚・靴](preview/shift-hem-and-feet.png)
- [中間姿勢の袖口・指先・スカートのひだ](preview/shift-hands-and-pleats.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-shift-rig-v1.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-shift-rig-v1.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-shift-rig-v1.model3.json)

袖口と手は同じ対応関係で位置合わせし、指の間の隙間を含めて一組の輪郭を使いました。スカートのひだは位置合わせした一組の描線を使い、広い陰影を補間しました。比較画像は入り、左への移動、中央通過、右への移動、待機に戻る途中を抜粋しています。

Cubism Coreで60fps、205フレームを描画して確認しました。同じ画角で測った裾の高さは全区間でY542〜543、両方の靴底はY920でした。靴の横方向の変動は最大0.5pxです。待機から測った裾中央の移動量は、画面左へ約13px、右へ約16pxで、原画との差は各キーで0.5px以内です。3.10秒から終了までは開始時の待機画面と一致しました。[検証記録](preview/shift-verification.json)

30fpsで作画を切り替える「左右の重心移動」専用の試作です。CAN3の再読込とCoreでの描画を確認済みです。Cubism EditorとVTube Studioの画面上での再生、顔追従や口パクとの組み合わせは未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` で編集用データとSDK 5.0用データを生成します。
2. `python source/preview_shift.py <作業フォルダー> <Cubismのappフォルダー>` で、ランタイム、比較資料、CMO3とCAN3をこのフォルダーに保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

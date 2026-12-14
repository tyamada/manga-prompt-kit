# 瀬尾凪 原画v3「お礼」モーション試作 v6

[「お礼」v5](../nagi-fullbody-new-art-v3-bow-rig-v5/)を残し、起き上がる1.73秒前後に、あご脇から襟へ伸びて見えていた淡い斜め線を整えました。[お礼03](../nagi-fullbody-new-art-v3/art/bow-03.png)と[お礼04](../nagi-fullbody-new-art-v3/art/bow-04.png)のあごの輪郭、襟先、リボンを対応させ、開眼のタイミングに合わせてあごの描線が一本につながるようにしました。

- [同じ画角の通し比較動画（左v5・右v6、無音）](preview/bow-v5-v6-before-after.mp4)
- [1.73秒前後のあご脇と襟の拡大](preview/bow-v5-v6-jaw-collar.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-bow-rig-v6.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-bow-rig-v6.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-bow-rig-v6.model3.json)

Cubism Coreで開始から待機に戻るまで、60fpsの161フレームを照合しました。画素の変更は1.63〜1.85秒のあご・襟周辺に収まり、モーションキー、裾の高さ、終了時の待機画面はv5と一致しました。CAN3の再読込も確認済みです。Cubism EditorとVTube Studioの画面上での再生は未確認です。[検証記録](preview/bow-v6-verification.json)

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv6を生成します。
2. `python source/preview_v6.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` でランタイムと比較資料を生成し、CMO3とCAN3を保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

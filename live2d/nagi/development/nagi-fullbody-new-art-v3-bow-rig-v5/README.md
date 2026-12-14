# 瀬尾凪 原画v3「お礼」モーション試作 v5

[「お礼」v4](../nagi-fullbody-new-art-v3-bow-rig-v4/)を残し、1.03秒前後の襟脇の淡い影と、画面左の後ろ髪の外縁に出ていた白い点線を修正しました。[お礼02](../nagi-fullbody-new-art-v3/art/bow-02.png)と[お礼03](../nagi-fullbody-new-art-v3/art/bow-03.png)の襟先・リボン・肩の線を中間姿勢の同じ位置に合わせ、襟脇の影をつなぎ直しました。後ろ髪は外側の毛束と隣の隙間を一組として補間し、原画の毛束の分かれ方を保ちました。

- [同じ画角の通し比較動画（左v4・右v5、無音）](preview/bow-v4-v5-before-after.mp4)
- [襟脇の拡大](preview/bow-v4-v5-collar.png) · [画面左の後ろ髪の拡大](preview/bow-v4-v5-rear-hair.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-bow-rig-v5.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-bow-rig-v5.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-bow-rig-v5.model3.json)

Cubism Coreで開始から待機復帰まで、60fpsの161フレームを比較しました。変更は0.90〜1.18秒付近の襟・後ろ髪周辺に収まっています。モーションキー、裾の高さ、終了時の待機画面はv4と一致しました。CAN3の再読込も確認済みです。Cubism EditorとVTube Studioの画面上での再生は未確認です。[検証記録](preview/bow-v5-verification.json)

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv5を生成します。
2. `python source/preview_v5.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` で、ランタイムと比較資料を生成し、CMO3・CAN3をこのフォルダーに保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

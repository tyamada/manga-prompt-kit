# 瀬尾凪 原画v3「説明」モーション試作 v1

[現行の全身原画v1](../nagi-fullbody-new-art-v1/)を保全し、「説明」の動きと作画を確認する専用のCubism編集データを別に作成しました。[原画v3の「説明01〜04」](../nagi-fullbody-new-art-v3/art/)と[分割PSD](../nagi-fullbody-new-art-v3-parts/)を使い、肩・ひじ・手首の位置から上腕袖と前腕袖を補間しています。袖口と手は同じ手首を基準にし、各コマにつき一つの輪郭にまとめました。

- [同じ画角の修正前後動画](preview/explain-before-after.mp4)
- [原画01〜04に対応する主要姿勢](preview/explain-key-poses.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-explain-rig-v1.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-explain-rig-v1.can3)

| 時間 | 動き |
| --- | --- |
| 0.00〜0.47秒 | 待機から右腕を差し出し、説明01へ |
| 0.47〜1.20秒 | 説明02を経て、説明03で手のひらを上に向ける |
| 1.20〜1.67秒 | 手のひらを上にした姿勢を保つ |
| 1.67〜2.80秒 | 説明04を経て待機に戻る |

モーションは30 fpsのコマを段階的に選びます。原画4姿勢の時刻は、現行版から最大約0.014秒の範囲で最寄りのコマに揃えました。Cubism Coreで差し出し、手のひら返し、戻しを確認し、60 fps相当の169点で右腕のコマが常に1枚だけ表示されること、および開始と終了が同じ画像に戻ることを確認しました。手を返す途中の指のしわと袖の陰影には補間による形の差が残っています。[Coreの確認記録](preview/core-verification.json)

WindowsのCubism Editor 5.3、JDK 17以降、Python、NumPy、OpenCV、Pillow、psd-toolsで `source/build.ps1` を実行すると再生成できます。確認用の比較動画にはFFmpegを使用します。引数は `source/preview_explain.py --help` で確認できます。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)

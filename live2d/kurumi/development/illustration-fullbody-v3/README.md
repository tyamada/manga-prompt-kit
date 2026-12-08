# 三輪くるみ 全身原画版 v3（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版v2](../illustration-fullbody-v2/README.md)（`aa3835a`）を基に、足を接地させたまま上半身を倒す会釈を追加しました。会釈の深さを `ParamKurumiBowDepth`（0〜1、既定値0）で指定します。頭・肩・胸元を既存の胴体デフォーマで連動させ、腕は胴側へ寄せています。会釈中も同じ顔のリグを使うため、顔向き・視線・目の開閉・口パクを重ねられます。

| 成果物 | 内容 |
| --- | --- |
| 編集用CMO3 | 会釈のデフォーマ、v2の顔と右腕 |
| SDK 5.0導入用ZIP | モデル、設定、モーション |
| model3.json | SDK 5.0ランタイムの入口 |
| [音声付き試写](preview/kurumi-v3-voice-sync.mp4) | 24秒。約20.4〜23.4秒が会釈 |
| [足元を含む連続姿勢](verification/bow-ground-contact.jpg) · [Core検証](verification/bow-check.json) | 接地と顔追従の測定 |

VTube Studioの `Bow` ホットキーで会釈できます。`Illustration Introduction` には、手振り、指差し、説明、会釈の順で収録しました。深いおじぎの原画モーションも残しています。深いおじぎは全身原画を切り替える方式で、今回の顔追従対応は会釈に限ります。

## 検証

Cubism Coreで会釈97フレームを確認しました。靴と靴下の頂点位置の変化は最大0.001 px未満です。会釈の深さ0、0.5、1で顔向き・視線・口の開閉が反映され、閉眼時に白目が消えることを確認しました。待機時と右腕の代表3姿勢では、v2と同じ入力でメッシュ位置が一致しました。

MacのSteam版 VTube Studio 1.35.10で通し再生を確認しました。会釈中に合成の顔入力を送り、左右の顔向き・横視線・開口の出力を確認しました。[実機検証](verification/native-check.json) · [通し再生の出力CSV](verification/native-playback.csv)

試写はCubism Coreで描画しています。v2の採用音声 **VOICEVOX:四国めたん（ノーマル）** を使い、口パクと字幕を同じ時間軸から書き出しました。動画の全尺デコードと、元音声に対する時間ずれ0サンプルを確認しました。[音声検証](verification/voice-check.json) · [利用条件とクレジット](../illustration-fullbody-history-license.md)

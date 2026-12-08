# 三輪くるみ 全身原画版 v4（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版 v3](../illustration-fullbody-v3/README.md)（`71421cb390da1926188979ef9ed1ba015d1855d3`）を基準にしました。顔の左右は浅い向きと深い向きの計4枚を描き、顔・前髪と横髪・後ろ髪を姿勢ごとに切り出しました。おじぎは既存4枚に下りと戻りの中間原画2枚を加え、頭部に加えて首・肩・襟・リボンを含む胴と両袖・両腕を切り出し直しました。腰位置をそろえ、スカート・脚・靴はv3のメッシュを使います。

| 成果物 | 内容 |
| --- | --- |
| 編集用CMO3 | v3を基に上半身と頭部の原画を組み込んだ編集データ |
| 分割PSD | 待機原画と新しい切り出しの49レイヤー |
| SDK 5.0導入用ZIP · model3.json | VTube Studio用設定・テクスチャ・モーション・既存表情 |
| [左右とおじぎの確認動画](preview/kurumi-v4-head-turn-bow.mp4) | 固定画角で左右向きとおじぎを確認。約6秒からおじぎ |
| [採用音声付き紹介試写](preview/kurumi-v4-voice-sync.mp4) | Cubism Coreで描画した24秒の試写。約20.4秒からおじぎ |
| [左右の比較](verification/turn-contact.jpg) · [おじぎの姿勢比較](verification/bow-contact.jpg) | 左右4姿勢と、おじぎ6姿勢の確認 |
| 切り出し元 · 配置表 | 原画、姿勢、パーツ名、Cubismキャンバス上の位置・倍率・描画順 |

## 再生と検証

VTube StudioではZIPを展開し、中の `kurumi-illustration-v4` フォルダーをアプリの Live2DModels に置きます。`Head Turn` で左右、`Bow` でおじぎ、`Illustration Introduction` で紹介モーションを再生します。

| パラメータ | 既定値 | 使用値 |
| --- | --- | --- |
| `ParamKurumiYawArt` | 0 | −2・−1は画面左、＋1・＋2は画面右。±2が深い向き |
| `ParamKurumiBowUpperArt` | 0 | 1〜6の各原画。下りは1→2→3→4、戻りは6→5→1→0 |
| `ParamKurumiBowDepth` | 0 | 0〜1。v3の既存会釈に使う深さ |

原画を表示している間は、描かれた目と口の形で再生します。原画の切り替えには段差があります。通常の待機・発話には既存の顔リグを使用します。まばたき・視線・口パクの合成は通常リグで確認し、左右の原画はモーションで呼び出す構成にしました。

[Cubism Coreの検証](verification/core-check.json)では、各姿勢で該当する原画だけが表示されること、おじぎで左右の靴と靴下の頂点位置が保たれること、通常リグでv3と同じ入力に対するメッシュ位置が一致することを確認しました。

MacのSteam版 VTube Studio 1.35.10で新しいモデルを読み込み、`Head Turn`・`Bow`・`Illustration Introduction` の全区間を再生しました。Public APIで左右の5状態とおじぎの7状態を取得しました。実カメラ・マイクと、アプリで映像と音声を同時収録した動画は今回未確認です。[実機検証](verification/native-check.json) · [パラメータ出力](verification/native-playback.csv)

試写には既存の **VOICEVOX:四国めたん（ノーマル）** を使用し、口パクと音声を同じ時間軸で出力しました。[音声検証](verification/voice-check.json) · [利用条件とクレジット](../illustration-fullbody-history-license.md)

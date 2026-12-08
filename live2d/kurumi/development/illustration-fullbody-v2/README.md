# 三輪くるみ 全身原画版 v2（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版v1](../illustration-fullbody-v1/README.md)（`d2ad913`）の原画19枚と、既存の顔・視線・表情を使用しました。右腕14姿勢は、上腕袖・肘から袖口と前腕・手の3メッシュに分け、既存の胴体変形の下に肩→肘→手首の回転デフォーマを配置しました。腕を上げると見える右肩口には布地の下地を追加しました。[手のひらを上にした姿勢の修正前後](verification/palm-shoulder-backing.png)

| 成果物 | 内容 |
| --- | --- |
| 編集用CMO3 | 右腕14姿勢の階層と既存の顔リグ |
| SDK 5.0導入用ZIP | VTube Studio用のモデル、設定、モーション |
| model3.json | SDK 5.0ランタイムの入口 |
| [音声付き試写](preview/kurumi-v2-voice-sync.mp4) | 約24秒。全身と手元を同じ時間軸で比較 |
| [v1・v2の姿勢比較](verification/shoulder-chain.jpg) · [Core検証](verification/core-check.json) | 14姿勢の親子関係と既存の顔メッシュの比較 |
| [元原画と分割PSD](../illustration-fullbody-v1/README.md#原画19枚) | v1の作画資料 |

## 右腕の動き

`ParamKurumiShoulderR`、`ParamKurumiElbowR`、`ParamKurumiWristR` の既定値はいずれも0、設定範囲は±6です。Coreで各軸を2度動かし、肩が3部位、肘が前腕と手、手首が手だけに効くことを14姿勢で確認しました。紹介試写では袖の接続を保つため、肩は最大1.2度、肘と手首はそれより小さく動かしています。正面と顔X ±8°で開眼・半目・閉眼を重ねた9条件では、既存部分のメッシュ位置がv1と一致しました。

ホットキー設定で `Wave`、`Point`、`Palm`、`Bow`、`Illustration Introduction` にキーを割り当てられます。手のシルエットは姿勢ごとに切り替えます。おじぎはv1の全身原画4枚を使っており、おじぎ中の顔追従と足幅の切り替わりは今後の調整項目です。

MacのSteam版 VTube Studio 1.35.10を前面に表示し、94メッシュの読み込み、4動作の通し再生、右肩・肘・手首の出力、既存の得意げ・驚きの表情と解除を確認しました。[実機検証](verification/native-check.json) · [出力CSV](verification/native-playback.csv)

## 音声付き試写

北海道動画計画の「最終WAVを確定してから同じ時間軸で口パク・字幕・映像を書き出す」方法に従いました。採用済みの四国めたん（ノーマル）の[紹介音声](../vts-sdk50-v4-tracking/kurumi-v4-introduction.mp4)から24 kHzのPCMを確定し、短時間音量から毎フレームの開口値を作っています。音声後の無音区間でおじぎを再生します。映像はCubism Coreで描画し、映像・音声とも0秒から書き出しました。全尺のデコード、最終ファイルと元音声の時間差、無音時の閉口を検証しています。[音声検証結果](verification/voice-check.json) · [口パクのタイムライン](verification/voice-timeline.csv)

音声は **VOICEVOX:四国めたん（ノーマル）** です。キャラクター・採用原画は こまいろ日和 / Komairo Hiyori によるものです。[利用条件とクレジット](../illustration-fullbody-history-license.md)

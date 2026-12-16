# 瀬尾凪 全身原画v3 表情・追従 v152

[v151](../nagi-fullbody-new-art-v3-tracking-v151/)を保全し、「説明」の0.833秒付近で指の開き方とひじ下の毛束を整えた開発版です。[v151と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[原画「説明02」との重ね合わせ](preview/explain02-v151-v152-overlay.jpg) · [波音リツ音声付き比較（左 v151、右 v152）](preview/v151-v152-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v152.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v152-VTS.zip)

## 調整と検証

0.833秒の原画「説明02」を基準に、0.767〜0.967秒の7コマを調整した。指は手首と袖口から離れた部分で輪郭を寄せた。ひじ下の後ろ髪は、毛束のつながりを保ちながら、スカート側へ沿う向きに寄せた。

Cubism Coreで単体85コマと通し567コマを比較した。変更は対象7コマの手と髪の範囲に収まり、v151の動き出し・待機復帰と足の接地を保っている。0.833秒の原画との測定結果を以下に示す。

| 部位 | 輪郭領域の一致率（IoU） | 輪郭間の距離の95パーセンタイル |
| --- | ---: | ---: |
| 指 | 78.30% → 91.37% | 8.00 → 3.70 px |
| ひじ下の毛束 | 57.83% → 62.22% | 22.84 → 10.77 px |

毛束の輪郭は近づいたが、毛束内部の陰影と分かれ方には差が残る。比較動画は採用シナリオの3.300〜6.600秒を同じ画角・音声で収録した。v152のVTube Studio再生は未確認。[測定値](preview/verification.json)

## 再生成

1. [v151の再生成手順](../nagi-fullbody-new-art-v3-tracking-v151/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v152.py <v151作業先> <v152作業先> <v152成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v152作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v152.py <v151/runtime> <v152作業先> <v152成果物先> <v151単体描画RGB> <v151通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

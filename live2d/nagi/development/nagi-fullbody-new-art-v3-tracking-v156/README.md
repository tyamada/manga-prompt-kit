# 瀬尾凪 全身原画v3 表情・追従 v156

[v155](../nagi-fullbody-new-art-v3-tracking-v155/)を保全し、「説明」の0.833秒付近でひじ下の毛束の描線の太さを整えた開発版です。[v155と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[原画「説明02」との重ね合わせ](preview/explain02-v155-v156-overlay.jpg) · [波音リツ音声付き比較（左 v155、右 v156）](preview/v155-v156-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v156.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v156-VTS.zip)

## 調整と検証

「説明」0.833秒の原画「説明02」を基準に、0.733〜0.967秒の8コマでひじ下の毛束の二つの描線を調整しました。外側の描線は少し広げ、内側は絞りました。各行の平均色を保ちながら狭い範囲の明暗だけを配分し直し、毛束の分かれ目と輪郭、周りの陰影を保っています。

| 0.833秒の描線 | 原画 | v155 | v156 |
| --- | ---: | ---: | ---: |
| 外側 | 3.31 px | 2.81 px | 3.00 px |
| 内側 | 1.98 px | 2.97 px | 2.88 px |

表は描線を横切る赤成分の明暗から換算した幅の目安です。測定範囲は外側が画面座標x=230付近の364〜374行、内側がx=244.5付近の367〜376行です。内側には幅の差が残っています。描線の濃淡を調整した結果、原画と重なる毛束領域の平均RGB差は34.45から34.61になりました。

Cubism Coreで単体85コマと通し567コマを比較し、対象8コマの描線周辺にだけ差が出ることを確認しました。毛束の輪郭の計測値、指、袖口、足の接地、動き出しと待機復帰はv155と一致しています。[測定値](preview/verification.json)

比較動画は採用シナリオの3.300〜6.600秒を同じ画角・音声で収録しました。v156のVTube Studio再生は未確認です。

## 0.833秒の全身原画

[「説明」の新規全身原画と生成記録](motion-art/)を追加しました。

## 再生成

1. [v155の再生成手順](../nagi-fullbody-new-art-v3-tracking-v155/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v156.py <v155作業先> <v156作業先> <v156成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v156作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v156.py <v155/runtime> <v156作業先> <v156成果物先> <v155単体描画RGB> <v155通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

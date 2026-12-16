# 瀬尾凪 全身原画v3 表情・追従 v158

[v157](../nagi-fullbody-new-art-v3-tracking-v157/)を保全し、「説明」の0.833秒付近で手の下に残った跡と、ひじ下の毛先を整えた開発版です。[新しい全身原画と生成記録](../nagi-fullbody-new-art-v3-tracking-v156/motion-art/) · [待機原画との位置合わせ](../nagi-fullbody-new-art-v3-tracking-v157/preview/explain-0833-idle-alignment.jpg)

[新規原画との重ね合わせ](preview/explain-0833-v157-v158-overlay.jpg) · [波音リツ音声付き通し比較（左 v157、右 v158）](preview/v157-v158-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v158.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v158-VTS.zip)

## 調整と検証

0.767〜0.933秒の6コマで、手の下の薄いにじみと毛束の付け根に残った肌色の小片を整えました。位置合わせ済み原画で背景に当たる範囲を使い、指と袖口の形を保ちました。ひじ下では、毛先がスカート脇へつながる角度と縁を原画に寄せました。

0.833秒の手の下で、原画が背景になっている測定範囲の平均コントラストは8ビット階調で12.21から2.11に下がりました。背景と5階調より大きく異なる画素は65から9に減りました。毛先の輪郭の一致率は95.32%から97.87%に上がりました。[測定値](preview/verification.json)

Cubism Coreで単体85コマと通し567コマを比較しました。指と袖口の保護範囲、足元はピクセル単位でv157と一致しています。比較動画は採用シナリオの3.300〜6.600秒を抜き出し、動作前から待機復帰まで同じ画角・音声で収録しました。v158のVTube Studio再生は未確認です。

## 再生成

1. [v157の再生成手順](../nagi-fullbody-new-art-v3-tracking-v157/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v158.py <v157作業先> <v158作業先> <v158成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v158作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v158.py <v157/runtime> <v158作業先> <v158成果物先> <v157単体描画RGB> <v157通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

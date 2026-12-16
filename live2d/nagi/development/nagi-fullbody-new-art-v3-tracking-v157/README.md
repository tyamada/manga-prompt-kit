# 瀬尾凪 全身原画v3 表情・追従 v157

[v156](../nagi-fullbody-new-art-v3-tracking-v156/)を保全し、「説明」の0.833秒付近を[新しい全身原画](../nagi-fullbody-new-art-v3-tracking-v156/motion-art/)に合わせた開発版です。

[待機原画と関節・靴底の照合](preview/explain-0833-idle-alignment.jpg) · [新規原画との重ね合わせ](preview/explain-0833-v156-v157-overlay.jpg) · [波音リツ音声付き通し比較（左 v156、右 v157）](preview/v156-v157-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v157.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v157-VTS.zip)

## 位置合わせと修正

640 × 960 pxの共通キャンバスで頭頂と靴底を基準に位置合わせしました。靴底の高さは待機原画の左右Y=920 pxに対し、新規原画は左右Y=919 pxでした。右腕の画像上の推定関節中心は、待機から新規原画へ、肩(247, 241) → (251, 239)、ひじ(231, 365) → (237, 339)、手首(210, 487) → (198, 340)に移りました。実際の回転軸はこの画像からは測定していません。[位置合わせと推定座標](preview/registration.json) · [位置合わせ済み透過原画](preview/explain-0833-registered.png)

0.733〜0.967秒の8コマで指の開き方、袖口の丸み、ひじ下の毛束を調整しました。元の画像の外へ出る指先は補助パーツでつなぎました。0.833秒の新規原画との比較では、指周辺の輪郭の一致率が64.29%から95.82%、ひじ下の毛束が72.88%から96.04%に上がりました。袖口周辺の平均RGB差は22.95から7.23に減りました。手の下の淡い跡と毛先の細部には差が残ります。

Cubism Coreで単体85コマと通し567コマを比較しました。8ビット階調で2以上の描画差は対象8コマの腕と髪の周辺に収まり、足元はピクセル単位で一致しました。待機中はテクスチャ再配置に伴う1階調の差を確認しました。比較映像は採用シナリオの3.300〜6.600秒で、動作前から待機復帰まで同じ画角と音声を使っています。v157のVTube Studio再生は未確認です。[測定値](preview/verification.json)

## 再生成

1. [v156の再生成手順](../nagi-fullbody-new-art-v3-tracking-v156/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v157.py <v156作業先> <v157作業先> <v157成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v157作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v157.py <v156/runtime> <v157作業先> <v157成果物先> <v156単体描画RGB> <v156通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

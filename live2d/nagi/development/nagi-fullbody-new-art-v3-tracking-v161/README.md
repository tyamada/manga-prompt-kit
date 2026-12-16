# 瀬尾凪 全身原画v3 表情・追従 v161

[v160](../nagi-fullbody-new-art-v3-tracking-v160/)を保全し、「説明」の0.833秒付近で小指の縁の淡いにじみを整えた開発版です。[新しい全身原画と生成記録](../nagi-fullbody-new-art-v3-tracking-v156/motion-art/) · [待機原画との位置合わせ](../nagi-fullbody-new-art-v3-tracking-v157/preview/explain-0833-idle-alignment.jpg)

[新規原画との重ね合わせ](preview/explain-0833-v160-v161-overlay.jpg) · [波音リツ音声付き通し比較（左 v160、右 v161）](preview/v160-v161-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v161.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v161-VTS.zip)

[「説明」0.667〜1.233秒の追加原画5枚](motion-art/) · [全身と右腕の一覧](motion-art/explain-0667-1233.jpg)

## 調整と検証

「説明」0.833秒の1コマで、小指の輪郭の外側に色が出ていたテクスチャ画素5つの透明度を調整しました。新しい原画で背景になっている範囲を照合し、指先の内側とその前後のコマの素材は保っています。

小指の直下の測定範囲では、背景との最大差が8ビット階調で7から3に下がり、5階調を超える画素は3から0になりました。平均差は0.164から0.073です。[測定値](preview/verification.json)

Cubism Coreで単体85コマと通し567コマを比較しました。実質的な描画差が対象の1コマの小指の縁に収まり、指の開き方・袖口・ひじ下の毛先・足元はv160と一致しています。比較動画は採用シナリオの3.300〜6.600秒を同じ画角・音声で収録し、待機に戻るところまで入れています。

## Windows版VTube Studioでの再生確認

VTube Studio 1.35.10でv160・v161を読み込み、同じ位置と倍率で「説明」を通常表示と拡大表示で再生しました。4回とも動作用の値が待機の0から129まで進み、再生後に0へ戻りました。通常表示の収録では両版の靴底の位置が全コマで一致しました。

[通常表示・拡大表示の通し比較（無音）](preview/v160-v161-vtube-studio-explain.mp4) · [0.833秒付近の小指の拡大比較](preview/vtube-studio-explain-0833.jpg) · [再生と画角の記録](preview/vtube-studio-explain-verification.json)

小指の下の差は通常表示では判別しづらく、拡大表示でも輪郭のごく小さな差に留まります。比較映像はCubism CoreのF025に近い腕の形を基準に、収録ごとに開始位置を一定時間ずらして揃えました。画像の時刻は目安です。実カメラ・実マイクによる入力は確認対象外です。

## 再生成

1. [v160の再生成手順](../nagi-fullbody-new-art-v3-tracking-v160/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v161.py <v160作業先> <v161作業先> <v161成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v161作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v161.py <v160/runtime> <v161作業先> <v161成果物先> <v160単体描画RGB> <v160通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

# 瀬尾凪 全身原画v3 表情・追従 v166

[v165](../nagi-fullbody-new-art-v3-tracking-v165/)を保全し、「説明」の動き出しと待機復帰で、画面右の肩から後ろ髪にかけての切り替わりを整えた開発版です。

[待機原画との重ね合わせ](preview/explain-shoulder-idle-overlay.jpg) · [波音リツ音声付き通し比較](preview/v165-v166-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v166.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v166-VTS.zip)

## 原画との再確認

[1.200秒・2.100秒の原画との比較](preview/explain-mid-return-art-audit.jpg)

「説明」の差し出し後半と戻りを、1.200秒の時刻指定原画、原画v3「説明04」、待機原画と共通画角で比較しました。1.200秒と2.100秒には原画と肩・後ろ髪の形に差が残ります。2.100秒の「説明04」には肩・袖の姿勢差も含まれます。動きのつながりで目立ったのは、2.500〜2.533秒に画面右の肩が待機時の輪郭へ一度に切り替わる箇所でした。0.133〜0.167秒には逆向きの切り替わりも見られました。

待機の胴体メッシュと「説明」の上半身メッシュでは、画面右肩にかかる顔向き用の補正量に差がありました。0.167〜0.300秒と2.367〜2.500秒に限り、その補正を画面右で段階的に弱め、同じ袖と髪の描線を保って待機につなぎました。

## 確認

Cubism Coreで単体85コマと採用シナリオ567コマを確認しました。画面右肩の外縁の最大移動は、最初の切り替わりで 7 → 1 px、最後の切り替わりで 7 → 1 pxでした。補間区間全体で、隣接コマ間の最大移動は 7 → 2 pxです。差し出す側の腕、0.733〜0.833秒の全画面、全コマの足元がv165と一致し、待機復帰後の描画は開始時と一致しました。[検証記録](preview/verification.json)

## Windows版VTube Studioでの確認

VTube Studio 1.35.10でv165とv166を読み込み、画面ホットキー2で「説明」を開始し、それぞれ待機に戻るまで収録しました。通常表示で頭頂と靴底が同じ位置に収まるよう揃え、肩の拡大は同じ収録を同一範囲・同倍率で切り出しました。

60 fpsの収録で、画面右の肩の外縁が切り替わる直前・直後の最大移動は、動き出しと待機復帰ともに **7 px → 1 px** でした。切り替えの前後も含めた最大移動は **7 px → 2 px** です。靴底の表示位置は両版とも再生中に変化しませんでした。映像は差し出す側の腕が動き始めた位置を基準に時刻を揃えています。実カメラ・実マイクは未使用です。

[全身と肩の通し比較（無音）](preview/v165-v166-vtube-studio-explain-shoulder.mp4) · [切り替え前後の拡大画像](preview/vtube-studio-explain-shoulder-transitions.jpg) · [画面上の測定記録](preview/vtube-studio-explain-verification.json)

## 再生成

1. [v165の再生成手順](../nagi-fullbody-new-art-v3-tracking-v165/#再生成)で編集素材、単体描画、通し描画を用意します。
2. `python source/prepare_v166.py <v165作業先> <v166作業先> <v166成果物先>` で両端の素材を更新します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v166作業先>` と `-Javac <javac.exe>` を渡します。編集用CMO3はビルド作業先に出力されます。
4. `python source/verify_v166.py <v165/runtime> <v166作業先> <v166成果物先> <v165単体描画RGB> <v165通し描画RGB> <承認済みWAV> <Cubismのapp> <位置合わせ済みの1.200秒原画>` でランタイム、ZIP、比較資料を生成します。1.200秒原画は[v86の再生成手順](../nagi-fullbody-new-art-v3-tracking-v86/#再生成)の `explain-036-registered.png` を使います。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

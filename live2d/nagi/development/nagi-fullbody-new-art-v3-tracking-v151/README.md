# 瀬尾凪 全身原画v3 表情・追従 v151

[v150](../nagi-fullbody-new-art-v3-tracking-v150/)を保全し、「説明」の動き出しと待機復帰で画面左の袖と後ろ髪の境を整えた開発版です。[v150と原画の比較記録](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[切り替え前後の拡大比較](preview/explain-transition-v150-v151.jpg) · [波音リツ音声付き比較（左 v150、右 v151）](preview/v150-v151-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v151.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v151-VTS.zip)

## 調整と検証

0.167〜0.233秒と2.433〜2.500秒の計6コマで、動作姿勢と待機原画の袖・後ろ髪の輪郭を行ごとに揃え、腕が動き始めるときと待機に戻るときに布と髪の境が近づくよう調整しました。共通の待機原画、袖口・手・足、モーションの入力は保っています。

Cubism Coreで単体85コマとナレーション付きの通し567コマを比較し、差は対象6コマの袖・後ろ髪の周辺に収まりました。対象領域の隣接コマの平均色差は、切り替えの0.167秒で9.13から6.72、2.533秒で10.81から7.66に減りました。入りの区間の最大値は9.13から8.73で、v151では0.267秒側に移りました。戻りの区間の最大値は10.81から7.66に減りました。[測定値](preview/verification.json)

比較動画は採用シナリオの3.300〜6.600秒を同一画角・同一音声で抜き出したものです。原画「説明02」との0.833秒付近の指・毛先の差は次の調整対象です。v151のVTube Studioでの再生は未確認です。

## 再生成

1. [v150の再生成手順](../nagi-fullbody-new-art-v3-tracking-v150/#再生成)と[原画比較](../nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)で編集素材、通し描画と「説明」単体描画を用意します。
2. `python source/prepare_v151.py <v150作業先> <v151作業先> <v151成果物先>` を実行します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v151作業先>` と `-Javac <javac.exe>` を渡します。
4. `python source/verify_v151.py <v150/runtime> <v151作業先> <v151成果物先> <v150単体描画RGB> <v150通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

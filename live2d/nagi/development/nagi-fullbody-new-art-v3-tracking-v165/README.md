# 瀬尾凪 全身原画v3 表情・追従 v165

[v164](../nagi-fullbody-new-art-v3-tracking-v164/)を保全し、「説明」の0.767秒で袖口側の毛先の下に残っていた淡い線を整えた開発版です。

[原画とv164・v165の重ね合わせ](preview/explain-0767-cuff-fringe-overlay.jpg) · [袖口と小指の連続コマ](preview/explain-cuff-fringe-transition.jpg) · [波音リツ音声付き通し比較](preview/v164-v165-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v165.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v165-VTS.zip)

## 調整

淡い線は、0.767秒の袖口の下で背景に残っていた毛先の半透明部分でした。[同時刻の原画](../nagi-fullbody-new-art-v3-tracking-v162/preview/registered-art/explain-023.png)で背景となる部分を照合し、孤立した線の画素の透明度だけを調整しました。

## 確認

Cubism Coreで単体85コマと採用シナリオ567コマを描画しました。変更は0.767秒の袖口下にある淡い線に収まり、袖・毛束の主な輪郭と手・袖口の位置はv164と一致しました。0.800秒・0.833秒は小指を含め全画面が一致し、足元は全コマで一致しました。最後は開始時と同じ待機姿勢に戻ります。

淡い線の範囲で背景との最大差は8ビット階調で 34 → 1、5階調を超える画素は 49 → 0 になりました。比較動画には同じ画角と採用済み波音リツ音声を使っています。VTube Studio上の再生は未確認です。[検証記録](preview/verification.json)

## 再生成

1. [v164の再生成手順](../nagi-fullbody-new-art-v3-tracking-v164/#再生成)で編集素材と単体・通しの描画を用意します。
2. `python source/prepare_v165.py <v164作業先> <v165作業先> <v165成果物先>` で0.767秒の素材を調整します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v165作業先>` と `-Javac <javac.exe>` を渡します。編集用CMO3はビルド作業先に出力されます。
4. `python source/verify_v165.py <v164/runtime> <v165作業先> <v165成果物先> <v164単体描画RGB> <v164通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

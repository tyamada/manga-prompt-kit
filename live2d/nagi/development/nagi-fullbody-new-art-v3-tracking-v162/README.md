# 瀬尾凪 全身原画v3 表情・追従 v162

[v161](../nagi-fullbody-new-art-v3-tracking-v161/)を保全し、「説明」の0.667〜1.233秒に対応する原画6枚を右腕・袖・ひじ下の描画に反映した開発版です。0.833秒には[既存の時刻指定原画](../nagi-fullbody-new-art-v3-tracking-v156/motion-art/)を使い、残りの5枚は[追加原画](../nagi-fullbody-new-art-v3-tracking-v161/motion-art/)を使いました。

[待機原画との関節・接地位置の重ね合わせ](preview/explain-idle-joints-overlay.jpg) · [6時点での原画・v161・v162の比較](preview/explain-six-keys-overlay.jpg) · [波音リツ音声付きの通し比較](preview/v161-v162-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v162.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v162-VTS.zip)

## 位置合わせと補間

640 × 960 pxの比較キャンバスで、頭頂の高さと左右の靴底を基準に原画6枚を等倍比率で拡縮・平行移動しました。靴底の上下差は待機原画から1 px以内です。右の肩・ひじ・手首は目視で中心を記録しました。動作原画に対するv161の位置差は、肩が約2〜5 px、ひじが約0〜14 px、手首が約1〜33 pxです。[計測と原画の位置](preview/registration.json)

0.767秒と1.067秒は手首の差が大きいため、原画の位置へ向かう変化量を控えめにし、肩・ひじ・手首の移動を前後のコマにも分散させました。右手・袖口・後ろ髪の色と描線は原画に合わせ、輪郭は各コマで揃えた一つの画像から表示します。0.833秒では小指の描線を保ちながら袖と毛束も照合しました。

## 確認

Cubism Coreで単体の85コマと、採用シナリオの567コマを確認しました。単体では0.533〜1.867秒に右腕とひじ下の描画差があり、足元の画素は全コマでv161と一致しました。最後は開始時と同じ待機姿勢に戻りました。比較動画は同じ画角で動作前から待機復帰までを収録し、両版に同じ採用済み波音リツ音声を合わせています。

袖・右手・ひじ下の比較範囲では、6時点すべてで原画との色差が下がり、5時点で輪郭の平均距離が縮まりました。0.767秒と1.067秒では手と袖口の位置に原画との差が残り、0.800秒から0.833秒にかけての描画変化量はv161よりやや大きくなっています。VTube Studio上の再生は未確認です。[検証記録](preview/verification.json)

## 再生成

1. [v161の再生成手順](../nagi-fullbody-new-art-v3-tracking-v161/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v162.py <v161作業先> <v162作業先> <v162成果物先>` で原画を位置合わせし、対象フレームを更新します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v162作業先>` と `-Javac <javac.exe>` を渡します。編集用CMO3はビルド作業先に出力されます。
4. `python source/verify_v162.py <v161/runtime> <v162作業先> <v162成果物先> <v161単体描画RGB> <v161通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

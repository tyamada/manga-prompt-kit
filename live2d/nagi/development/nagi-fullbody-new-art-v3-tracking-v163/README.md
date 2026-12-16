# 瀬尾凪 全身原画v3 表情・追従 v163

[v162](../nagi-fullbody-new-art-v3-tracking-v162/)を保全し、「説明」の0.767秒と1.067秒で手と袖口を時刻指定原画に近づけ、0.800〜0.833秒の腕の入りを整えた開発版です。

[原画とv162・v163の重ね合わせ](preview/explain-poses-overlay.jpg) · [0.800〜0.833秒前後のコマ比較](preview/explain-bridge-0800-0833.jpg) · [波音リツ音声付きの通し比較](preview/v162-v163-explain-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v163.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v163-VTS.zip)

## 調整

0.767秒では右手と袖口を画面左へ寄せ、1.067秒では左上へ寄せて手のひらを原画の傾きに近づけました。変更は前後のコマに分散させ、ひじ側までゆるやかに減衰させました。0.800秒の指先は0.833秒の輪郭を基準に描画位置を合わせ、同じ輪郭が二重に出ないよう袖地の内側でつなぎました。

原画は[v162で待機原画と揃えた共通キャンバス](../nagi-fullbody-new-art-v3-tracking-v162/preview/explain-idle-joints-overlay.jpg)を使用しました。

## 確認

Cubism Coreで単体85コマと、同じ画角・採用済み波音リツ音声を使った567コマのシナリオを描画しました。単体の足元は全コマでv162と一致し、0.833秒は小指を含め全画面が一致しました。最後は開始時と同じ待機姿勢に戻ります。

| 時刻 | 原画との手の中心の差 | 袖口に接する手首の推定位置の差 |
| --- | --- | --- |
| 0.767秒 | 26.9 → 15.8 px | 21.5 → 10.1 px |
| 1.067秒 | 22.4 → 4.1 px | 15.0 → 4.2 px |

手と手首の位置は描画の肌色領域から推定しています。0.800〜0.833秒の腕周辺の平均画素変化量は 8.29 → 7.02 に下がりました。直前の0.767〜0.800秒は 6.38 → 9.64 で、拡大表示ではこの切り替わりが残ります。VTube Studio上の再生は未確認です。[検証記録](preview/verification.json)

## 再生成

1. [v162の再生成手順](../nagi-fullbody-new-art-v3-tracking-v162/#再生成)で編集素材と通し・単体の描画を用意します。
2. `python source/prepare_v163.py <v162作業先> <v163作業先> <v163成果物先>` で右腕の素材を更新します。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v163作業先>` と `-Javac <javac.exe>` を渡します。作業先に編集用CMO3が出力されます。
4. `python source/verify_v163.py <v162/runtime> <v163作業先> <v163成果物先> <v162単体描画RGB> <v162通し描画RGB> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、比較資料を生成します。

原画・モデルは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

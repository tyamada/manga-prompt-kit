# 三輪くるみ 全身原画版 v9（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版 v8](../illustration-fullbody-v8/README.md)（`8a7dad96ced8573111312759542cd561dfbcc660`）の閉じ口を修正しました。採用全身立ち絵から口の線を抽出し、閉じ口を正面のキャンバス座標に配置しました。顔角度・開口値・口形が0のキーを追従の基準にしています。閉じ口の表示が薄くなる間も、同じ顔角度では閉じ口の位置を保ちます。

開口値0.049までは閉じ口、0.051からは開口を表示します。中間の幅0.002で表示を切り替えます。発話と表情の設定、左右向きとおじぎの原画はv8から引き継いでいます。

## 検証

口の線の明暗から計測した正面・閉口時の中心は、原画との距離が約44 pxから約6 pxになりました。Cubism Coreで顔の傾き0°・±8°と開口値8段階の24通りを確認しました。同じ顔角度では閉じ口の頂点位置が切り替え中も一致し、閉口から最初に開口だけが表示される状態までの口の線の中心差は約6 pxでした。代表の左右向きとおじぎの3フレームはv8と画素単位で一致しました。

| 成果物 | 内容 |
| --- | --- |
| [原画と修正前後の比較画像](verification/closed-mouth-comparison.jpg) | 閉じ口、開き始め、首の傾き |
| [比較動画](preview/kurumi-v9-mouth-comparison.mp4) | 無音。約2秒から小さく開口し、約5秒から発話の動き |
| 編集用CMO3 · 導入用ZIP · model3.json | Cubism SDK 5.0ランタイムと編集ファイル |
| [Cubism Core検証](verification/closed-mouth-core.json) · [利用条件](../illustration-fullbody-history-license.md) | 計測、確認範囲とクレジット |

VTube Studioへ導入する際は、ZIP内の `kurumi-illustration-v9` を Live2DModels フォルダーに置きます。

MacのSteam版VTube Studio 1.35.10で、左右向き・おじぎ・紹介の3モーションを通し再生しました。[実機確認](verification/native-check.json) · [パラメータ記録](verification/native-playback.csv)

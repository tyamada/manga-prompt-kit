# 三輪くるみ 全身原画版 v8（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

[全身原画版 v7](../illustration-fullbody-v7/README.md)（`75d5c5fc358f6c76a3d7840c7130278295280d44`）から正面の顔リグを調整しました。採用全身立ち絵の瞳・目頭・目尻、鼻と口角を参照し、左右の目の部品と眉を配置し直しました。閉じ口には既存の閉じ口用イラストを使い、無音時と開口時を切り替えます。閉じ口も顔の上下・左右・傾きに連動します。左右向きのイラストと胸元の修正にはv7の構成を使用しています。

## 検証結果

正面の虹彩メッシュ中心の高低差は24 pxから2 pxになりました。Cubism Coreで、閉眼、片目の半開き、視線移動、笑い目・口形と口パク、顔の傾き±8°、顔X±8°を組み合わせて確認しました。左右4姿勢の原画表示は同じ入力でv7と画素単位で一致しました。目や口の形は動作に使う既存のパーツを調整しています。

MacのSteam版VTube Studio 1.35.10で、左右向き・おじぎ・紹介の3モーションを通し再生しました。[実機確認](verification/native-check.json) · [パラメータ記録](verification/native-playback.csv)

| 成果物 | 内容 |
| --- | --- |
| [正面の比較画像](verification/front-face-comparison.jpg) | 採用原画、v7、v8、閉眼・発話・傾き |
| [v7とv8の比較動画](preview/kurumi-v8-front-face-comparison.mp4) | 無音の検証動画。静止・まばたき・視線・口パク・傾き |
| 編集用CMO3 · 導入用ZIP · model3.json | Cubism SDK 5.0ランタイムと編集ファイル |
| [Cubism Core検証](verification/front-face-core.json) · [利用条件](../illustration-fullbody-history-license.md) | 計測とクレジット |

VTube Studioへ導入する際は、ZIP内の `kurumi-illustration-v8` を Live2DModels フォルダーに置きます。

# 瀬尾凪 全身原画v3 表情・顔向き原画v2

[設定画v2](../nagi-setting-art-v2/nagi-setting-turnaround.png)と[全身原画v3の待機姿勢](../nagi-fullbody-new-art-v3/art/idle.png)を基に、表情と顔の向きの原画を新規に描き起こしました。紺紫の髪、左右非対称の前髪、紫の虹彩、冬の室内制服を参照しました。[表情・追従試作v1](../nagi-fullbody-new-art-v3-tracking-v1/)のモデルと確認資料は保全しています。

| 内容 | 枚数 | 確認画像 |
| --- | ---: | --- |
| 顔の向き | 5 | [正面と左右2段階](preview/head-turn-five.png) · [旧版との比較](preview/head-turn-before-after.png) |
| 通常顔・採用表情・発話表情 | 8 | [表情一覧](preview/expression-keys.png) · [旧版との比較](preview/expression-before-after.png) |
| 微笑んだ状態の口の開閉 | 5 | [表情一覧](preview/expression-keys.png) |
| まばたきと視線 | 8 | [表情一覧](preview/expression-keys.png) |

「少し考える」「静かに驚く」「安心して笑う」は、それぞれ中間と決め形を用意しました。口の原画は閉口、浅い開口、半開口、広い開口、最大開口の5段階です。まばたきは半目、両目閉じ、左右の片目閉じ、視線は上下左右を収録しました。

`art/` の個別PNGは520×462 pxです。頭頂・顎の高さを目安に拡大率と上下位置を揃え、表情・目・口の原画は鼻、顔向きの原画はリボンの結び目を水平方向の基準にしました。顔向きの左右は画面基準です。ファイル名の ±8・±16 は試作v1のキーへの割り当て候補です。絵の向きの実測値ではありません。

`sheets/` に生成した原画シート、[artwork.json](artwork.json) に切り出し位置と配置を保存しています。[描画指示](prompts.md)の英語プロンプトと設定画・待機原画を使って描画しました。今回は原画制作までです。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

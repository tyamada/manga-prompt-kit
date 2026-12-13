# 瀬尾凪 全身原画v3 表情・追従試作v28

[v27](../nagi-fullbody-new-art-v3-tracking-v27/)を保全し、「あいさつ」の戻りを調整した。1.70秒を中心に肩から上腕袖の外側を原画04の輪郭に寄せ、胸側と袖口側へ補正を弱めた。1.77秒付近ではv26の同じコマから袖の内側のしわを参照し、袖口の下に重なっていた斜めのしわを整理した。手と手首の周囲を保護し、動きのキーを保った。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒と1.77秒の原画・v27・v28の拡大](preview/wave-upper-sleeve-detail.jpg)
- [同じ画角の通し比較（無音）](preview/wave-v27-v28.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v28.model3.json)
- [肩・しわ・手首の測定](preview/wave-upper-sleeve-verification.json) · [通し再生とほかの3動作の検証](preview/wave-return-verification.json)

1.70秒の肩・上腕袖を囲う範囲で、原画04との平均輪郭差は15.34 pxから2.01 px、最大差は20.25 pxから5.83 pxになった。腕側全体の平均輪郭差は4.11 pxから2.69 px。1.77秒の袖口下の指定範囲では、輪郭検出で拾う線の画素が154から117に減った。通常の布のしわは拡大画像で確認できる。

1.57〜1.97秒の全13コマで、手の肌色マスク、手の中心と手首の測定位置はv27と一致した。Coreで「あいさつ」の全83コマを確認し、待機復帰、ほかの3動作の全272コマも確認した。原画04は1.70秒に対応する静止画。ほかの時刻の重ね合わせは戻りの軌道を見るためのもの。1.70秒の指先と袖口の原画との差は残る。腕側全体の輪郭はフェーズ2.5の目安に未達。VTube Studio実機と音声付き試写は未確認。

## 再生成

1. [v27の再生成手順](../nagi-fullbody-new-art-v3-tracking-v27/#再生成)でv26とv27の作業先を準備する。
2. `python source/prepare_wave_upper_sleeve.py <v27作業先> <v26作業先> <v28作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv28を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v28作業先> <Cubismのapp> --base <v27モデルのフォルダー> --target <v28モデルのフォルダー> --return-phase` を渡す。
5. `python source/verify_wave_upper_sleeve.py <v28作業先>` で1.57〜1.97秒の重ね合わせと測定を生成する。CMO3と確認用ZIPはv28の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

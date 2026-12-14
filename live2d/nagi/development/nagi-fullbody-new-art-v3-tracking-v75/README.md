# 瀬尾凪 全身原画v3 表情・追従試作v75

[v74](../nagi-fullbody-new-art-v3-tracking-v74/)を保全し、「左右の重心移動」の0.500秒付近で画面左の裾と背景が接する縁を[原画「重心移動01」](../nagi-fullbody-new-art-v3/art/shift-01.png)に近づけた。

- [同じ画角の通し比較（左 v74、右 v75）](preview/v74-v75-shift.mp4)
- [0.500秒の裾の拡大比較（原画、v74、v75）](preview/shift-01-hem.jpg)
- [測定値](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v75.model3.json)

## 修正内容

裾の斜めの縁で背景と混ざる画素を優先し、固定画角のサンプルに寄与する各テクスチャ画素の透明度と色を個別に調整した。50%不透明度で見た固定画角の輪郭は、8ビットに量子化した後も補正した各コマで維持した。前後のコマでは、裾の位置に沿わせた補正を対象時刻から離れるにつれて弱めた。

## 確認結果

Cubism Coreで0〜3.400秒を60 fpsで205コマ比較した。0.500秒で背景に接する淡い縁に絞った平均RGB差は255階調で2.649 → 2.558。裾の測定帯全体では0.816 → 0.850で、対象の淡い縁での改善と引き換えに、広い範囲の平均差はわずかに増えた。

画素差は0.367〜0.650秒の18コマで画面左の裾の局所だけに収まった。袖口・手の輪郭とスカート脇のすき間は画素単位で一致し、靴底座標と裾全体・中央の高さは全区間で差が0 pxだった。0.933秒と「重心移動03〜04」の対応時刻も画素単位で一致し、3.067秒で開始と同じ待機画面に戻った。VTube Studio実機での再生は今回の確認範囲外。

## 再生成

1. [v74の再生成手順](../nagi-fullbody-new-art-v3-tracking-v74/#再生成)を実行し、v74の作業先と比較出力の `shift-hem-74.rgb` を用意する。
2. `python source/prepare_shift_hem.py <v74作業先> <shift-hem-74.rgb> <v75作業先>` で色差を補正する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v75.py <v74のruntime> <v75作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_shift_hem.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、拡大比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

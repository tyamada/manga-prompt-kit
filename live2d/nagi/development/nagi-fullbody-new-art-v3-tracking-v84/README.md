# 瀬尾凪 全身原画v3 表情・追従試作v84

[v83](../nagi-fullbody-new-art-v3-tracking-v83/)を保全し、「少し考える」100%で画面左の眉にかかる前髪の毛先を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に合わせて延ばした。

- [正面と左右斜めの通し比較（左 v83、右 v84、無音）](preview/v83-v84-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [毛先と画面左の眉の拡大（原画・v83・v84）](preview/screen-left-brow.jpg)
- [正面と左右斜めの半目・閉眼・片目閉じ、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [ArtMeshの測定](preview/eye-geometry.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v84.model3.json)

## 修正内容

毛先を左下へ細く延ばした。開眼・半目・閉眼の描画を照合して、まぶたの暗い描線に補正がかからないようにした。顔角度X ±8°から外側への補正は徐々に弱まり、±13°でゼロになる。

## 確認結果

正面100%の640×960画像で、毛先の紺色が見える最下端はv83でY125、v84でY128。原画のY128に揃った。毛先周辺の平均RGB差（255階調）は55.206から48.782に減った。画面左の眉は原画と同じX294から見え、見える列の合計はv83・v84とも11 px（原画は10 px）。

Cubism Coreで顔角度X −8°・0°・＋8°を往復し、まばたき・視線・口の開閉を重ねた。静止姿勢と約4.5秒の通し再生を合わせた156コマで、まぶた・白目・虹彩と画面右の眉の12個のArtMeshの頂点位置と不透明度はv83と一致した。閉眼・片目閉じの9条件で、閉じた目は視線入力を変えても描画が変わらず、開いた目だけが反応した。画面右の眉と口の比較範囲は通し再生で画素単位で一致し、最後は開始時の通常顔に戻った。原画との重ね合わせは正面で実施した。VTube Studio実機での再生は未確認。

## 再生成

1. [v83の再生成手順](../nagi-fullbody-new-art-v3-tracking-v83/#再生成)に沿って作業先と描画クラスを用意する。
2. `python source/extend_thinking_tip.py <v83作業先> <v84作業先> <描画クラスのフォルダー> <Cubismのapp>` で前髪の補正素材を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v84.py <v83のruntime> <v84作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. [v82のArtMesh検証コード](../nagi-fullbody-new-art-v3-tracking-v82/source/VerifyEyeGeometry.java)を使う。引数はv83とv84のMOC3、比較作業先の `thinking-v83.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

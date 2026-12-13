# 瀬尾凪 全身原画v3 表情・追従試作v83

[v82](../nagi-fullbody-new-art-v3-tracking-v82/)を保全し、「少し考える」100%で画面左の眉にかかる前髪の毛先を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v82、右 v83、無音）](preview/v82-v83-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [毛先と画面左の眉の拡大（原画・v82・v83）](preview/screen-left-brow.jpg)
- [正面と左右斜めの半目・閉眼・片目閉じ、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [ArtMeshの測定](preview/eye-geometry.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v83.model3.json)

## 修正内容

原画の毛束は眉を横切った先で左下に向かって細くなる。v82の毛束の色を使って丸く見える下端を細く伸ばした。まぶたの開閉で描画が変わる画素にマスクをかけ、眉が見える区間と目の開閉を保った。補正は顔角度X ±8°から外側へ徐々に弱め、±13°でゼロになる。

## 確認結果

正面100%の固定画角で、画面左の眉が見え始める位置はX294で原画と一致した。見える列の合計はv82・v83とも11 px（原画は10 px）。毛先の範囲で原画との平均RGB差（255階調）は58.111から50.146に減った。毛先の長さにはまだ差がある。

Cubism Coreで顔角度X −8°・0°・＋8°を往復し、まばたき・視線・口の開閉を重ねた。静止姿勢と約4.5秒の通し再生を合わせた156コマで、まぶた・白目・虹彩と画面右の眉を構成する12個のArtMeshの頂点位置と不透明度はv82と一致した。閉眼・片目閉じの9条件で、閉じた目は視線入力を変えても描画が変わらず、開いた目だけが反応した。画面右の眉と口の比較範囲は通し再生で画素単位で一致し、最後は開始時の通常顔に戻った。原画との重ね合わせは正面で実施した。VTube Studio実機での再生は未確認。

## 再生成

1. [v82の再生成手順](../nagi-fullbody-new-art-v3-tracking-v82/#再生成)に沿って作業先と描画クラスを用意する。
2. `python source/taper_thinking_fringe.py <v82作業先> <v83作業先> <描画クラスのフォルダー> <Cubismのapp>` で前髪の補正素材を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v83.py <v82のruntime> <v83作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. [v82のArtMesh検証コード](../nagi-fullbody-new-art-v3-tracking-v82/source/VerifyEyeGeometry.java)を使う。引数はv82とv83のMOC3、比較作業先の `thinking-v82.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

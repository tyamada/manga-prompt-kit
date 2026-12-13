# 瀬尾凪 全身原画v3 表情・追従試作v79

[v78](../nagi-fullbody-new-art-v3-tracking-v78/)を保全し、「少し考える」100%で眉の線と前髪との重なりを[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v78、右 v79、無音）](preview/v78-v79-thinking.mp4)
- [原画v2 50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [0°・±8°の半目、閉眼、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v79.model3.json)

## 修正内容

画面左の眉 の弧を抑え、前髪の束の間に原画に近い高さで線が見えるようにした。画面右の眉は外側を延ばし、弧の曲がりと傾きを調整した。旧眉線を薄くする肌色の補修が新しい眉線にかかりにくいよう、画面左の補修範囲を絞った。v78の左右のまぶた・白目・虹彩の設定と、口の入力を引き継いだ。

## 確認結果

原画v2の100%と比べ、眉帯の平均RGB差は255階調で44.112 → 43.738。画面左の眉が前髪から見える範囲は61.604 → 57.901、画面右の眉は43.732 → 42.691だった。左の前髪の間に見える線は原画のほうがまだ長く、全体の改善は小幅。50%も併記した。

Cubism Coreで正面と左右斜め（顔角度X −8°、0°、＋8°）の開眼・半目・両目閉眼・片目閉じを照合した。静止姿勢と4.5秒の往復を合わせた156コマで、まぶた・白目・虹彩の10 ArtMeshの頂点と不透明度がv78と完全に一致した。[目の形状の測定](preview/eye-geometry.json)

9条件の閉眼・片目閉じでは、閉じた目の描画は視線を変えても画素単位で一致した。片目閉じでは開いている目だけが反応した。口の範囲の描画差は通しで最大1階調で、開始と終了は同じ通常顔だった。斜めは追従の確認に用い、原画の重ね合わせは正面で行った。VTube Studio実機での再生と音声との同期は今回の確認範囲外。

## 再生成

1. [v78の再生成手順](../nagi-fullbody-new-art-v3-tracking-v78/#再生成)にあるv77の作業先を用意する。
2. `python source/prepare_thinking.py <v77作業先> <v79作業先>` で修正素材と編集用Javaを作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v79.py <v78のruntime> <v79作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. `source/VerifyEyeGeometry.java` をCubism Core JARに対してコンパイルし、JREにCubismのDLLフォルダーを渡して実行する。引数はv78とv79のMOC3、比較作業先の `thinking-v78.csv`、測定値の `timeline` 先頭行にあるパラメータ名を記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

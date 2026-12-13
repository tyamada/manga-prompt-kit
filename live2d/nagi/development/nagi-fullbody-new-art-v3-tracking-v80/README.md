# 瀬尾凪 全身原画v3 表情・追従試作v80

[v79](../nagi-fullbody-new-art-v3-tracking-v79/)を保全し、「少し考える」100%で画面左の眉が前髪の間から見える長さを[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v79、右 v80、無音）](preview/v79-v80-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [100%の画面左眉の拡大比較（原画・v79・v80）](preview/screen-left-brow.jpg)
- [0°・±8°の半目、閉眼、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v80.model3.json)

## 修正内容

画面左の眉線を、前髪の束の間にある二つの肌のすき間に沿って補った。前髪で隠れるはずの部分は角度ごとの前髪素材の透明度でマスクした。追加した線は50%で透明、100%で表示される。左右の目と画面右の眉はv79のキーを継承した。

## 確認結果

正面100%の固定画角で、暗い眉線が上下を肌に挟まれて見える列数は原画10 px、v79は5 px、v80は11 pxだった。見える長さは原画に近づいた。前髪の分け目の位置に差があり、見える区間の端は原画と一致していない。画面左の眉を含む比較範囲の平均RGB差は57.901 → 58.521で、線の位置と色には差が残る。50%の画面左眉の同じ比較範囲は58.462で一致した。

Cubism Coreで正面と左右斜め（顔角度X −8°、0°、＋8°）の開眼・半目・両目閉眼・片目閉じと、4.5秒の往復再生を確認した。静止姿勢を含む156コマで、左右のまぶた・白目・虹彩と画面右の眉の12 ArtMeshの頂点座標および不透明度がv79と一致した。[ArtMeshの測定](preview/eye-geometry.json)

閉じた目の範囲は、9条件で視線を変えても画素単位で一致した。片目閉じでは開いている目だけが反応した。画面右眉の範囲と口の範囲の差は最大1階調で、開始と終了の通常顔は画素単位で一致した。斜めは動作確認に用い、原画の重ね合わせは正面で行った。VTube Studio実機での再生と音声との同期は今回の確認範囲外。

## 再生成

1. [v79の再生成手順](../nagi-fullbody-new-art-v3-tracking-v79/#再生成)にあるv77の作業先を用意する。
2. `python source/prepare_thinking.py <v77作業先> <v80作業先>` で眉の補足素材と編集用Javaを作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v80.py <v79のruntime> <v80作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. `source/VerifyEyeGeometry.java` をCubism Core JARに対してコンパイルし、DLLフォルダーを指定したJREで実行する。引数はv79とv80のMOC3、比較作業先の `thinking-v79.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

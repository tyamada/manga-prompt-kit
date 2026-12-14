# 瀬尾凪 全身原画v3 表情・追従試作v81

[v80](../nagi-fullbody-new-art-v3-tracking-v80/)を保全し、「少し考える」100%で画面左の眉が前髪から見え始める位置を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v80、右 v81、無音）](preview/v80-v81-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [100%の画面左眉の拡大比較（原画・v80・v81）](preview/screen-left-brow.jpg)
- [0°・±8°の半目、閉眼、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v81.model3.json)

## 修正内容

眉の位置で、画面左の前髪が原画より内側にかぶっていた。v80を角度ごとに開眼と閉眼で描画し、眉を覆う前髪の細い縁と眉線をまとめて局所的に補正した。開眼と閉眼で描画が変わる領域を補正から除外し、濃い髪の上に眉線が浮かないようにした。補正は50%で透明、100%で全量を適用する。v80のまぶた・白目・虹彩と、画面右の眉のキーを継承した。

## 確認結果

正面100%の固定画角で、画面左の眉が見え始める位置は原画X294、v80のX298からv81のX294に揃った。髪の色を判定から除き、肌に挟まれた眉線が見える列の合計はv80・v81とも11 px。原画は10 pxだった。原画との左眉の範囲の平均RGB差は255階調で58.521 → 35.014。50%の比較画像は画素単位で一致した。

正面と左右斜め（顔角度X −8°、0°、＋8°）でまばたき、視線、口の開閉を重ねた。静止姿勢と4.5秒の通し再生を合わせた156コマで、まぶた・白目・虹彩と画面右の眉の12 ArtMeshの頂点座標と不透明度はv80と完全に一致した。[ArtMeshの測定](preview/eye-geometry.json)

閉眼・片目閉じの9条件で、閉じた目は視線入力を変えても描画が一致し、開いた目だけが反応した。画面右の眉と口の比較範囲は通しで画素単位で一致し、同じ通常顔に戻った。原画との形の比較は正面で実施した。VTube Studio実機での再生や音声との同期は今回の確認範囲外。

## 再生成

1. [v80の再生成手順](../nagi-fullbody-new-art-v3-tracking-v80/#再生成)でv80の作業先と描画クラスを用意する。
2. `python source/align_brow_start.py <v80作業先> <v81作業先> <描画クラスのフォルダー> <Cubismのapp>` で眉と前髪の補足素材を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v81.py <v80のruntime> <v81作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. `source/VerifyEyeGeometry.java` をCubism Core JARに対してコンパイルし、DLLフォルダーを指定したJREで実行する。引数はv80とv81のMOC3、比較作業先の `thinking-v80.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

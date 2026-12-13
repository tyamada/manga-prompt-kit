# 瀬尾凪 全身原画v3 表情・追従試作v82

[v81](../nagi-fullbody-new-art-v3-tracking-v81/)を保全し、「少し考える」100%で画面左の眉にかかる前髪の縁を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v81、右 v82、無音）](preview/v81-v82-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [前髪と画面左の眉の拡大（原画・v81・v82）](preview/screen-left-brow.jpg)
- [正面と左右斜めの半目・閉眼・片目閉じ、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [ArtMeshの測定](preview/eye-geometry.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v82.model3.json)

## 修正内容

眉が見え始める位置を合わせたv81では、前髪の縁が数ピクセルの高さで横に移動し、縁が折れて見えていた。v82では眉の高さでの移動量を維持し、上下の広い範囲で移動量が徐々に変わるように補正した。開眼と閉眼で変化する画素を補正範囲から除き、その周囲でも補正を徐々に弱めた。

## 確認結果

正面100%の640×960画面で、画面左の眉は原画と同じX294から見え、見える列の合計はv81・v82とも11 px（原画は10 px）。前髪の縁を含む範囲の原画との平均RGB差（255階調）は38.722から26.812に減った。50%と通常顔の確認画像は画素単位で一致した。

Cubism Coreで顔角度X −8°・0°・＋8°を往復し、まばたき・視線・口の開閉を重ねた。静止姿勢と約4.5秒の通し再生を合わせた156コマで、まぶた・白目・虹彩と画面右の眉を構成する12個のArtMeshの頂点位置・不透明度はv81と一致した。閉眼・片目閉じの9条件で、閉じた目は視線入力を変えても描画が変わらず、開いた目だけが反応した。画面右の眉と口の比較範囲は通し再生で画素単位で一致し、最後は開始時の通常顔に戻った。原画との重ね合わせは正面で実施した。VTube Studio実機での再生は未確認。

## 再生成

1. [v80の再生成手順](../nagi-fullbody-new-art-v3-tracking-v80/#再生成)に沿って作業先と描画クラスを用意する。
2. `python source/smooth_brow_fringe.py <v80作業先> <v82作業先> <描画クラスのフォルダー> <Cubismのapp>` で前髪の補正素材を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v82.py <v81のruntime> <v82作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. `source/VerifyEyeGeometry.java` をCubism Core JARに対してコンパイルし、DLLフォルダーを指定したJREで実行する。引数はv81とv82のMOC3、比較作業先の `thinking-v81.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

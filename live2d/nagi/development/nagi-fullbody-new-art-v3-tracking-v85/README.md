# 瀬尾凪 全身原画v3 表情・追従試作v85

[v84](../nagi-fullbody-new-art-v3-tracking-v84/)を保全し、「少し考える」100%で画面左の眉にかかる前髪の毛先の幅を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)に近づけた。

- [正面と左右斜めの通し比較（左 v84、右 v85、無音）](preview/v84-v85-thinking.mp4)
- [原画v2の50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [毛先と画面左の眉の拡大（原画・v84・v85）](preview/screen-left-brow.jpg)
- [正面と左右斜めの半目・閉眼・片目閉じ、視線と開口](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [ArtMeshの測定](preview/eye-geometry.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v85.model3.json)

## v85のモーション動画

ランタイムに登録された4つの動作と顔の左右往復を、Cubism Coreで固定画角の無音動画にした。各動画には全身と拡大を並べ、前後に0.4秒の待機を入れた。全5本の再生を確認し、各モーション自体の開始・終了姿勢が待機と画素単位で一致した。

- [あいさつ](preview/motions/nagi-v85-wave.mp4)
- [説明](preview/motions/nagi-v85-explain.mp4)
- [お礼](preview/motions/nagi-v85-bow.mp4)
- [左右の重心移動](preview/motions/nagi-v85-shift.mp4)
- [顔の左右往復](preview/motions/nagi-v85-turncheck.mp4)
- [再生と待機復帰の確認結果](preview/motions/verification.json)
- [指定14時点の新規原画と参照コマの比較](motion-art/README.md)


## 修正内容

原画に比べて細かった、眉より下の毛束を広げた。先端と眉の高さで補正がゼロになるようにし、縁の幅が徐々に変わるようにした。開眼・半目・閉眼を照合したマスクで、まぶたの描線を補正から外した。

## 確認結果

正面100%の640×960画像で、原画より細かった位置（Y126）の幅を1 pxから原画と同じ2 pxに広げた。先端の高さはv84・v85・原画ともY128で、画面左の眉が見え始める位置はX294、見える列の合計はv84・v85とも11 px（原画は10 px）。毛先周辺と原画との平均RGB差（255階調）は48.782から46.891に減った。Y124とY125には、それぞれ1 pxの幅の差が残っている。

Cubism Coreで顔角度X −8°・0°・＋8°を往復し、まばたき・視線・口の開閉を重ねた。静止姿勢と約4.5秒の通し再生を合わせた156コマで、まぶた・白目・虹彩と画面右の眉を構成する12個のArtMeshの頂点位置と不透明度はv84と一致した。閉眼・片目閉じの9条件で、閉じた目は視線入力を変えても描画が変わらず、開いた目だけが反応した。画面右の眉と口の比較範囲は通し再生で画素単位で一致し、最後は開始時の通常顔に戻った。原画との重ね合わせは正面で実施した。VTube Studio実機での再生は未確認。

## 再生成

1. [v83の再生成手順](../nagi-fullbody-new-art-v3-tracking-v83/#再生成)に沿って作業先と描画クラスを用意する。
2. `python source/widen_thinking_tip.py <v83作業先> <v85作業先> <描画クラスのフォルダー> <Cubismのapp>` で前髪の補正素材を作る。v84と同じv83の素材から、毛先を延ばす補正と幅の補正をまとめて生成する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v85.py <v84のruntime> <v85作業先> runtime` でVTube Studio用ZIPとランタイムを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。
6. [v82のArtMesh検証コード](../nagi-fullbody-new-art-v3-tracking-v82/source/VerifyEyeGeometry.java)を使う。引数はv84とv85のMOC3、比較作業先の `thinking-v84.csv`、測定値の `timeline` 先頭行のキーを記載順にカンマでつないだ文字列。

モーション動画は `python source/preview_motions.py <作業出力先> <描画クラスのフォルダー> <Cubismのapp>` で再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

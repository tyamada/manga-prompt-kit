# 瀬尾凪 全身原画v3 表情・追従試作v58

[v57](../nagi-fullbody-new-art-v3-tracking-v57/)を保全し、「お礼」で頭を最も深く下げた1.233秒付近の、画面右の袖脇に見える後ろ髪を調整した。

- [同じ画角の通し比較（左 v57、右 v58）](preview/v57-v58-bow.mp4)
- [原画「お礼03」との重ね合わせ](preview/bow03-hair-overlay.jpg)
- [測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v58.model3.json)

## 修正内容と確認

原画「お礼03」では分かれて見える細い毛束が、v57の描画では半透明の縁でつながって見えていた。毛束の不透明な部分の位置と色を保ち、縁と先端の透明度を調整した。頭を下げ切る直前と起き上がり始めには補正量をなだらかに変えた。

Cubism Coreで0〜2.667秒の161点を同じ画角で比較した。目元・襟・肩を含む画面上部と、裾・足を含む下部は全点でv57と画素単位で一致した。v57で修正した1.933秒、2.133秒、2.267秒も画面全体が一致した。裾の高さと左右の靴底座標の差は0 pxで、2.333秒に開始時と同じ待機姿勢へ戻った。袖・後ろ髪と太ももの旧分割境界では横線の再発は見られなかった。

640×960の固定画角で、原画「お礼03」と毛先を含む31×75 pxの範囲を照合した。輪郭差は平均0.88から0.31 px、最大8.00から1.41 pxに縮まった。

## 再生成

1. [v57の再生成手順](../nagi-fullbody-new-art-v3-tracking-v57/#再生成)でv57の作業先を用意する。
2. `python source/prepare_bow_deep_hair.py <v57作業先> <v58作業先>` で後ろ髪の先端を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v58.py <v57のruntime> <v58作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_deep_hair.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、原画との重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

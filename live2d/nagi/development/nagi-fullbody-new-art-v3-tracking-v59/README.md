# 瀬尾凪 全身原画v3 表情・追従試作v59

[v58](../nagi-fullbody-new-art-v3-tracking-v58/)を保全し、「お礼」の0.433秒と0.800秒で、画面左の肩から上腕袖が原画より外へ張り出していた箇所を整えた。原画「お礼01」「お礼02」の輪郭を基準に、袖のしわと肩に接する後ろ髪も含め、同じ素材の上で水平方向に変形した。前後の姿勢で補正量をなだらかに変えた。

- [同じ画角の通し比較（左 v58、右 v59）](preview/v58-v59-bow.mp4)
- [原画「お礼01〜02」との重ね合わせ](preview/original-overlay.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v59.model3.json)

## 確認結果

画面左の肩・上腕袖の測定範囲で、原画との最大輪郭差は0.433秒で12.00 → 2.00 px、0.800秒で9.00 → 2.00 pxに縮まった。

Cubism Coreで0〜2.667秒の161点を比較した。全点で画面右の肩と両目の描画がv58と画素単位で一致し、閉眼から開眼までのモーションは同一だった。裾の高さと靴底の座標差は0 px。旧分割境界の横線は再発せず、2.333秒に開始時と同じ待機描画へ戻った。

## 再生成

1. [v58の再生成手順](../nagi-fullbody-new-art-v3-tracking-v58/#再生成)でv58の作業先を用意する。
2. `python source/prepare_bow_left_shoulder.py <v58作業先> <v59作業先>` で画面左の肩と上腕袖を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v59.py <v58のruntime> <v59作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_left_shoulder.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、重ね合わせと測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

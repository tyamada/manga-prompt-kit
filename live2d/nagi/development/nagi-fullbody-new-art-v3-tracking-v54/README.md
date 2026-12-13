# 瀬尾凪 全身原画v3 表情・追従試作v54

[v53](../nagi-fullbody-new-art-v3-tracking-v53/)を保全し、「お礼」の0.433秒と0.800秒で、画面右の肩から上腕袖が原画より外へ張り出していた箇所を整えた。原画「お礼01」「お礼02」の輪郭を基準に、袖のしわと肩に接する後ろ髪も含め、元の一枚絵の上で水平方向に変形した。前後の姿勢で補正量をなだらかに変えた。

- [同じ画角の通し比較（左 v53、右 v54）](preview/v53-v54-bow.mp4)
- [原画「お礼01〜02」との重ね合わせ](preview/original-overlay.jpg)
- [測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v54.model3.json)

## 確認結果

640×960の固定画角で、画面右の肩から上腕袖の輪郭の最近傍距離を測った。

| 時刻 | 原画 | 測定範囲の最大輪郭差 v53 → v54 |
| --- | --- | ---: |
| 0.433秒 | お礼01 | 14.14 → 2.00 px |
| 0.800秒 | お礼02 | 11.18 → 2.00 px |

Cubism Coreで0〜2.667秒の161点を確認した。修正で変化したのは0.233〜1.083秒の上半身で、旧分割境界を含む画面Y=331以降は全点でv53と画素単位で一致した。上半身と太ももの横線の再発は見られず、裾の高さと左右の靴底座標の差は0 px。2.333秒で開始時の待機描画に戻った。今回はCubism Coreの描画で確認した。

## 再生成

1. [v53の再生成手順](../nagi-fullbody-new-art-v3-tracking-v53/#再生成)でv53の作業先を用意する。
2. `python source/prepare_bow_shoulder.py <v53作業先> <v54作業先>` で肩と上腕袖を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v54.py <v53のruntime> <v54作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_shoulder.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、重ね合わせと測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

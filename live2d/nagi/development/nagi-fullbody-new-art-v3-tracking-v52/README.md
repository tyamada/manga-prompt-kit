# 瀬尾凪 全身原画v3 表情・追従試作v52

[v51](../nagi-fullbody-new-art-v3-tracking-v51/)を保全し、「説明02」に対応する0.833秒付近で、画面左に見える右袖の下の細い毛束を調整した。原画より長く見えていた先端の透明度を調整し、前後の姿勢で調整量をなだらかに変えた。

- [原画02との重ね合わせ](preview/explain-02-hair-tip-overlay.png)
- [VTube Studioの通し比較（左 v51、右 v52）](preview/v51-v52-vts-explain.mp4)
- [測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v52.model3.json)

## 確認結果

640×960の固定画角で、原画と描画の輪郭の最近傍距離を両方向から測った。

| 計測範囲 | 最大輪郭差 v51 → v52 | 平均輪郭差 v51 → v52 |
| --- | ---: | ---: |
| 袖下の毛束先端 | 5.39 → 2.24 px | 0.62 → 0.37 px |
| 右腕側全体（後ろ髪の外縁を含む） | 5.39 → 4.12 px | 0.53 → 0.51 px |

Cubism Coreで全170点を比較した。画素の変化は0.733〜0.950秒の毛束先端付近に収まり、説明01・03・04の照合姿勢と共通待機はv51と画素単位で一致した。右袖と後ろ髪を横切っていた線の測定範囲も全点でv51と一致した。

Windows版VTube Studioで開始前から待機復帰まで同じ位置と倍率で収録した。全身と右腕の拡大を並べ、手・袖の動きでフレームを同期した。左右の靴底の移動は両版とも計測上0 pxだった。

## 再生成

1. [v51の再生成手順](../nagi-fullbody-new-art-v3-tracking-v51/#再生成)でv51の作業先を用意する。
2. `python source/prepare_explain_hair_tip.py <v51作業先> <v52作業先>` で毛束先端を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v52.py <v51のruntime> <v52作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の再描画手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)で版を指定し、v51・v52のCore出力を同じ作業先に保存する。VTube Studioで両版を同じ位置と倍率で収録し、`python source/verify_explain_hair_tip.py <Core出力先> preview --v51 <v51収録> --v52 <v52収録>` で再比較する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

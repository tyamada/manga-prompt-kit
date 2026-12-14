# 瀬尾凪 全身原画v3 表情・追従試作v51

[v50](../nagi-fullbody-new-art-v3-tracking-v50/)を保全し、「説明」の原画01（0.467秒）、原画02（0.833秒）、原画04（2.100秒）を同じ画角で照合した。三つの姿勢に共通する肩周辺の後ろ髪の外縁に加え、01・02では右袖の下で毛束が分かれる隙間、04では指先の間の隙間を調整した。どの原画にも部分的に透明な画素があるが、モデルで描画すると隙間が短く・狭く見えていた。元の描線の位置を基準に透明度を補い、前後の姿勢で調整量をなだらかに変えた。

- [原画01・02・04との重ね合わせ](preview/explain-01-02-04-overlay.png)
- [VTube Studioの通し比較（左 v50、右 v51）](preview/v50-v51-vts-explain.mp4)
- [測定結果](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v51.model3.json)

## 確認結果

640×960の固定画角で、原画と右腕側の輪郭の最近傍距離を両方向から測った。

| 照合した姿勢 | 右腕側の最大輪郭差 v50 → v51 | 今回調整した隙間の周辺 |
| --- | ---: | ---: |
| 説明01 · 0.467秒 | 7.00 → 4.47 px | 後ろ髪 7.00 → 3.61 px |
| 説明02 · 0.833秒 | 7.07 → 5.39 px | 後ろ髪 7.07 → 5.39 px |
| 説明04 · 2.100秒 | 7.07 → 5.00 px | 指先 7.07 → 1.41 px |

肩に沿う後ろ髪の最大輪郭差は三姿勢とも1.41 px。説明02では袖下の毛束先端側に最大5.39 pxの差があり、5 pxの目安をわずかに超えている。説明03に対応する1.20秒、共通待機、旧分割境界の測定範囲はCubism Coreの比較でv50と画素単位で一致した。

Windows版VTube Studioで「説明」の開始前から待機復帰までを同じ画角で収録した。比較動画は手・袖の動きを使ってフレームを同期し、左右の靴底の移動は両版とも計測上0 pxだった。


## 再生成

1. [v50の再生成手順](../nagi-fullbody-new-art-v3-tracking-v50/#再生成)でv50の作業先を用意する。
2. `python source/prepare_explain_openings.py <v50作業先> <v51作業先>` で「説明」の素材を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v51.py <v50のruntime> <v51作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の再描画手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)でv50・v51のCore描画を保存する。両方のVTube Studio収録を同じ位置と倍率で用意し、`python source/verify_explain_openings.py <Core出力先> preview --v50 <v50収録> --v51 <v51収録>` で再比較する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

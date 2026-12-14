# 瀬尾凪 全身原画v3 表情・追従試作v65

[v64](../nagi-fullbody-new-art-v3-tracking-v64/)を保全し、「お礼」の2.133〜2.167秒付近で胸元に下りる毛束とブラウスの陰影が淡く重なっていた箇所を調整した。

- [同じ画角の通し比較（左 v64、右 v65）](preview/v64-v65-bow.mp4)
- [原画「お礼04」・待機原画との胸元の比較](preview/chest-comparison.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v65.model3.json)

## 修正内容と確認

原画「お礼04」と待機原画の毛先の位置を基準に、待機へ戻る途中の毛先の高さを決めた。胸元ではリボンの下、毛先、ウエストの高さをそろえ、位置を合わせた一つの描画からブラウスの陰影を出した。前後の姿勢で補正量をなだらかに変えた。

Cubism Coreで0〜2.667秒の161点を同じ画角で比較した。変更は胸元に収まり、耳・まぶた・両肩・後ろ髪と、裾・足元の描画を保った。裾の高さと左右の靴底座標の差は0 px。2.333秒に開始時と同じ待機姿勢へ戻った。変化した画素は画面X=253〜392、Y=272〜371の範囲に収まり、全身のシルエットは全区間で一致し、旧分割境界の横線は再発しなかった。

## 再生成

1. [v64の再生成手順](../nagi-fullbody-new-art-v3-tracking-v64/#再生成)でv64の作業先を用意する。
2. `python source/prepare_bow_chest.py <v64作業先> <v65作業先>` で胸元の毛束と陰影を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v65.py <v64のruntime> <v65作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_chest.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、原画との比較、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

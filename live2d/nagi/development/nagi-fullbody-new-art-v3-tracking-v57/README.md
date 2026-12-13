# 瀬尾凪 全身原画v3 表情・追従試作v57

[v56](../nagi-fullbody-new-art-v3-tracking-v56/)を保全し、「お礼」が待機に戻るときに見える後ろ髪と袖を調整した。

- [同じ画角の通し比較（左 v56、右 v57）](preview/v56-v57-bow.mp4)
- [1.933秒の「お礼04」との重ね合わせ](preview/bow04-hair-overlay.jpg)
- [2.133〜2.267秒の袖と後ろ髪の拡大](preview/return-shading.jpg)
- [測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v57.model3.json)

## 修正内容

1.933秒では、原画「お礼04」に合わせて画面左の袖脇で分かれる後ろ髪の先端と隙間を整えた。原画と重ね、描画で広がって見えていた半透明の毛先を絞った。2.133〜2.267秒では、待機原画の袖と後ろ髪の陰影を、動いている袖の外縁に位置合わせした。現在の姿勢の外形を保ち、境目に残っていた二重の陰影を弱めた。

## 確認結果

Cubism Coreで、動き始めから待機に戻るまでの161点を固定画角で比較した。v56の「お礼」モーションをそのまま継承し、目元は画素単位で一致した。裾の高さと左右の靴底の座標差は0 pxで、2.333秒に開始時と同じ待機描画に戻った。旧分割境界の高さを全区間で照合し、連続した横線の再発は見られなかった。

1.933秒の毛束先端を含む40×72 pxの範囲では、原画との輪郭の平均距離が1.46から0.90 pxに縮まり、輪郭で囲まれる範囲の重なりは85.30%から95.09%になった。 最大値は袖の明るい画素を輪郭として拾う位置に残った。

## 再生成

1. [v56の再生成手順](../nagi-fullbody-new-art-v3-tracking-v56/#再生成)でv56の作業先を用意する。
2. `python source/prepare_bow_hair.py <v56作業先> <v57作業先>` で後ろ髪と袖の素材を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v57.py <v56のruntime> <v57作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_hair.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、原画との重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

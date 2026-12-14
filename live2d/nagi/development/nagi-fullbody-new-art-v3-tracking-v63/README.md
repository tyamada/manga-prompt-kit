# 瀬尾凪 全身原画v3 表情・追従試作v63

[v62](../nagi-fullbody-new-art-v3-tracking-v62/)を保全し、「お礼」で頭を最も深く下げた1.233秒付近の、画面左の袖脇に残っていた後ろ髪の毛束の分かれ目を調整した。

- [同じ画角の通し比較（左 v62、右 v63）](preview/v62-v63-bow.mp4)
- [原画「お礼03」との重ね合わせ](preview/bow03-left-hair-overlay.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v63.model3.json)

## 修正内容と確認

原画「お礼03」の毛束に沿って、描画時に二つのすき間を狭く見せていた半透明の縁を絞った。特に袖に近い細いすき間が始まる位置を調整した。毛束の濃い部分と袖の輪郭を保ち、前後の姿勢で補正量をなだらかに変えた。

640×960の固定画角で二つのすき間を含む33×86 pxの範囲を照合した。原画との輪郭差は平均0.84から0.26 px、最大6.32から2.24 pxに縮まった。

Cubism Coreで0〜2.667秒の161点を比較した。耳・まぶた・両肩を含む画面上部と、裾・足を含む下部は全点でv62と画素単位で一致した。裾の高さと左右の靴底座標の差は0 px。旧分割境界の横線の再発は見られず、2.333秒に開始時と同じ待機姿勢へ戻った。

## 再生成

1. [v62の再生成手順](../nagi-fullbody-new-art-v3-tracking-v62/#再生成)でv62の作業先を用意する。
2. `python source/prepare_bow_left_hair.py <v62作業先> <v63作業先>` で画面左の袖脇の後ろ髪を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v63.py <v62のruntime> <v63作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_left_hair.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

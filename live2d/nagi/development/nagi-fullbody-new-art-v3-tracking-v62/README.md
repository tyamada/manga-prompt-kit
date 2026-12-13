# 瀬尾凪 全身原画v3 表情・追従試作v62

[v61](../nagi-fullbody-new-art-v3-tracking-v61/)を保全し、「お礼」の1.167秒と1.667秒付近で、開いた目の上まつ毛と閉じ目の線が淡く重なっていた箇所を整えた。

- [同じ画角の通し比較（左 v61、右 v62）](preview/v61-v62-bow.mp4)
- [閉じ際・開き始めのまぶたの拡大比較](preview/lid-comparison.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v62.model3.json)

## 修正内容と確認

開いた目と閉じ目で描線の高さをそろえて切り替え、閉じ際と開き始めには閉じ目側の線だけが描画されるようにした。閉眼カーブと完全に閉じたときの描線はv61の設定を保った。1.133秒と1.700秒付近では、開きが細い段階でも閉じ目側の線が主に見える。

Cubism Coreで0〜2.667秒の161点を比較した。1.167秒と1.667秒では開眼側の上下の描線が描画されず、閉じ目側の線だけが表示された。耳と両肩の描画はv61と全点で画素単位で一致し、裾の高さと左右の靴底座標の差は0 px。2.333秒に開始時と同じ待機姿勢へ戻った。旧分割境界の横線は再発しなかった。

## 再生成

1. [v61の再生成手順](../nagi-fullbody-new-art-v3-tracking-v61/#再生成)でv61の作業先を用意する。
2. `python source/prepare_bow_lids.py <v61作業先> <v62作業先>` でまぶたの描線の位置合わせと切り替えキーを追加する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v62.py <v61のruntime> <v62作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_lids.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、まぶたの拡大と測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

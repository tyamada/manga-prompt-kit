# 瀬尾凪 全身原画v3 表情・追従試作v47

[フェーズ2.5制作計画](../../docs/fullbody-phase-2-5-plan.md)に沿い、[v46](../nagi-fullbody-new-art-v3-tracking-v46/)を保全して「説明」を修正した。

- [v46・v47の通し比較](preview/v46-v47-explain.mp4) · [0.77秒の比較画像](preview/v46-v47-explain-077.png)
- [原画「説明01〜04」とv47の重ね合わせ](preview/art/fixed.jpg) · [0.10秒刻みの右腕](preview/art/right-arm-strip.jpg)
- [v46の原画照合と通し描画](../nagi-fullbody-phase-2-5/explain-v46/) · [v47の原画との測定値](preview/art/measurements.json) · [v46とv47の検証結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v47.model3.json)

## 原因と修正

原画01〜04と右腕側の輪郭が最も近い時刻は、調べた範囲で従来の0.467・0.833・1.200・2.100秒だった。拡大すると、v46では画面の同じ高さで、右袖のしわと後ろ髪をまたいで明るい横線が出た。素材を切り分けるY=357に対応する描画上のY=334で、隣接行との明度差が大きくなっていた。

「説明」の57姿勢で、分かれていた上下の素材を元の座標で一枚につなぎ、仕切り線をまたぐ一つのArtMeshで描画した。素材の絵とモーションのキーは引き継いだ。腕から下の画素が含まれる結合メッシュは、アトラスの再構成とともにメッシュ密度を見直した。

## 確認結果

Cubism Coreで差し出し始めから待機復帰まで、2.8秒のモーションを60 fps相当で170点描画した。約0.77秒では対象行が上下の隣接行より平均17.88階調明るかった状態から、0.64階調暗い状態になった。測定した8時刻で、修正後の明るい方向の差は最大0.79階調だった。開始と終了の待機はv47内で画素単位で一致し、両足の接地計測点は全区間で同じだった。ほかの3動作は269点でRGB各チャンネルの最大差1階調だった。

原画01〜04との右腕側の平均輪郭差は0.96〜1.57 pxで、最大差は原画03相当の1.20秒で13 px残る。袖のしわと後ろ髪の描き分けにも中間姿勢で差が残る。共通待機とほかの動作の分割境界は今回の修正対象外。v47のVTube Studio実機表示は未確認。


## 再生成

1. [v46の手順](../nagi-fullbody-new-art-v3-tracking-v46/#再生成)でv46の作業先を用意する。
2. `python source/prepare_explain_join.py <v46作業先> <v47作業先>` で「説明」の上下素材を結合する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用データを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v47.py <v46のruntime> <v47作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv47の作業先に保存する。
5. [比較手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)で、同じ出力作業先にv46とv47の60 fps描画を保存し、`python source/verify_explain_join.py <出力作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v19

[v18](../nagi-fullbody-new-art-v3-tracking-v18/)を基に、「あいさつ」の約1.25秒で画面左の前腕袖に見えた薄い重なりを修正しました。

- [同じ固定画角の全身・前腕袖の通し比較](preview/v18-v19-wave-sleeve-comparison.mp4)
- [1.25秒とその前後の拡大比較](preview/v18-v19-wave-sleeve-closeups.png)
- [Cubism Coreの検証記録](preview/v19-verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v19.model3.json)

## 修正と確認

袖から胴を横切る薄い線は、上下2枚に分かれたArtMeshが接する高さに出ていました。「あいさつ」で使う72コマで上下を一枚にまとめました。約1.25秒の前後では、同じ袖の内側から色を取り、外側に重なっていた陰影を一筋に整えました。この陰影修正では素材のアルファを保ち、手首やひじの座標とモーションのキーはv18と共通です。

Cubism Coreで動作開始の0.5秒前から待機復帰後まで、30 fps・116コマを同じカメラと表情入力で比較しました。約1.25秒では、薄い横線があった行の明るさの突出が隣接行に対して平均26.774から0.044に減りました（RGB各チャンネル0〜255）。全区間で靴底の高さは一定で、待機復帰直後と比較動画の最後は開始前と同じ描画でした。「説明」「お礼」「左右の重心移動」の各5姿勢では、v18との色差は全チャンネルで最大1階調でした。

比較動画は無音です。Mac版VTube Studioでの再生は未確認です。

## 再生成

1. [v18の再生成手順](../nagi-fullbody-new-art-v3-tracking-v18/#再生成)に沿ってv18作業フォルダーを用意します。
2. `python source/prepare_v19.py <v18作業先> <v19作業先>` で描画素材を更新します。ひじと手首の参照座標は [wave-forearm-guide.json](source/wave-forearm-guide.json) に保存しています。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)の作業フォルダーにv19作業先を指定し、CMO3とSDK 5.0ランタイムを書き出します。
4. `python source/verify_v19.py <v19作業先> <Cubismのapp>` で比較画像・動画と検証結果を保存します。CMO3とVTube Studio確認用ZIPはv19作業先にあります。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v100

[v99](../nagi-fullbody-new-art-v3-tracking-v99/)を保全し、「あいさつ」の戻り1.83秒で、ひじの下に見える後ろ髪の外側の毛先を整えた。

- [戻りの1.80・1.83・1.87秒の拡大比較](preview/wave-return-hair.jpg)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v99・右 v100、無音）](preview/v99-v100-wave.mp4)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v100.model3.json)

## 調整内容

1.83秒では、外側の細い毛束が途中で薄くなって、先だけが途切れたように見えていた。1.87秒の毛束を参照し、1.83秒の根元の位置に合わせて外側の一束を補間した。隣の毛束との隙間と、ひじに接する根元の描線を残した。

## 確認結果

Cubism Coreの描画で、腕の上げ始めから待機に戻るまで前後の待機を含む106コマを、同じ画角で比較した。差分は1.83秒の後ろ髪付近に収まった。手首の測定座標と手の肌色領域の中央値が一致し、1.77秒の姿勢も全画素で一致した。モーション曲線、靴の画素、開始・終了の待機姿勢も一致した。VTube Studioでの再生は未確認。

## 再生成

1. [v99の手順](../nagi-fullbody-new-art-v3-tracking-v99/#再生成)で、v99の作業先と `v99-wave.rgb` を用意する。
2. `python source/prepare_v100.py <v99作業先> <v100作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v100.py <v99のruntime> <v100作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v100.py <v99作業先> <v100作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと比較動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v99

[v98](../nagi-fullbody-new-art-v3-tracking-v98/)を保全し、「あいさつ」の戻りでひじの下に見える後ろ髪を調整した。

- [戻りの1.80・1.83・1.87秒の拡大比較](preview/wave-return-hair.jpg)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v98・右 v99、無音）](preview/v98-v99-wave.mp4)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v99.model3.json)

## 調整内容

戻りの1.83秒と1.87秒で、ひじの下に出る毛束の半透明の縁を近くの髪色になじませ、毛先の周囲に残るごく薄い画素の不透明度を下げた。1.87秒の補正を弱め、既存の毛束の描線につないだ。

## 確認結果

Cubism Coreの描画で、腕を上げ始めてから待機に戻るまで前後の待機を含む106コマを同じ画角で比較した。差分は1.83秒と1.87秒の後ろ髪付近に収まり、変更した2コマでも手首の測定座標と手の肌色領域の中央値が一致した。1.77秒の姿勢は画面全体で画素が一致した。モーション曲線、靴の画素、開始と終了の待機姿勢も一致した。1.83秒には毛束の細い分かれ目が見える。今回は縁の色と不透明度を調整した。VTube Studioでの再生は未確認。

## 再生成

1. [v98の手順](../nagi-fullbody-new-art-v3-tracking-v98/#再生成)でv98の作業先と `v98-wave.rgb` を用意する。
2. `python source/prepare_v99.py <v98作業先> <v99作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v99.py <v98のruntime> <v99作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v99.py <v98作業先> <v99作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

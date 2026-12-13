# 瀬尾凪 全身原画v3 表情・追従試作v41

[v40](../nagi-fullbody-new-art-v3-tracking-v40/)を保全した。「あいさつ」の約1.70秒で縫い目の前腕側に残っていた淡い縁を、周辺の布の陰影になじませた。縫い目から少し離れた布の明度を基準に、細い帯の明部を抑えた。素材7枚の色を調整し、輪郭、不透明度、モーション、変形キーを保持した。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v41.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v40-v41-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v40-v41-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v40-v41-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v40-v41-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で画面ボタンから「あいさつ」を再生し、腕の上げ始めから待機への復帰まで確認した。通常表示と約1.45倍の拡大表示で、v40の前回収録とv41を同じ画角に揃え、約1.70秒の手の形で時刻を合わせた。

約1.70秒の拡大画像で縫い目に沿う9箇所を測った。帯のピークと近くの布の明度差は、9箇所の平均で8.34から5.57階調に減った。拡大表示で淡い帯の差を確認でき、縫い目は暗い線として読める。通常表示での差は小さい。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち、1.60〜1.80秒の7コマに画素差が出た。1.70秒の縫い目の測定位置と中心の平均明度148.4は一致し、両縁の平均明度勾配は41.5から40.85階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv40と画素単位で一致した。

## 再生成

1. [v40の再生成手順](../nagi-fullbody-new-art-v3-tracking-v40/#再生成)でv40の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v40作業先> <v41作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v41.py <v40のruntime> <v41作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv41の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

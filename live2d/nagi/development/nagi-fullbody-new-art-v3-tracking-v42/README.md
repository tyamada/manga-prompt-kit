# 瀬尾凪 全身原画v3 表情・追従試作v42

[v41](../nagi-fullbody-new-art-v3-tracking-v41/)を保全した。「あいさつ」の約1.70秒で縫い目の前腕側に残っていた淡い帯を、周りの布の陰影になじませた。前腕側の布の明度に合わせ、明るさが浮く部分を狭い範囲で抑えた。素材7枚の色を調整し、輪郭、不透明度、モーション、変形キーを保持した。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v42.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v41-v42-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v41-v42-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v41-v42-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v41-v42-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で画面ボタンから「あいさつ」を再生し、腕の上げ始めから待機への復帰まで確認した。通常表示と約1.45倍の拡大表示で、前回のv41収録と今回のv42収録を同じ画角に揃え、約1.70秒の手の形で時刻を合わせた。

約1.70秒の拡大画像の同じ9箇所で、帯の明度のピークと近くの布の明度差を比較した。9箇所の平均は5.57から3.53階調に減った。拡大表示では前腕側の帯が目立ちにくくなり、縫い目は暗い線として読める。通常表示での差は小さい。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち1.60〜1.80秒の7コマに画素差があった。1.70秒の縫い目の測定位置は一致し、中心の平均明度は148.4から148.3、両縁の平均明度勾配は40.85から39.9階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv41と画素単位で一致した。

## 再生成

1. [v41の再生成手順](../nagi-fullbody-new-art-v3-tracking-v41/#再生成)でv41の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v41作業先> <v42作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v42.py <v41のruntime> <v42作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv42の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

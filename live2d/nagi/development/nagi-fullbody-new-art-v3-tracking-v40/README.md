# 瀬尾凪 全身原画v3 表情・追従試作v40

[v39](../nagi-fullbody-new-art-v3-tracking-v39/)を保全した。「あいさつ」の約1.70秒で、袖口の縫い目に沿う淡い縁が前腕側に残っていた。縫い目の下の狭い範囲を、近くの布の陰影になじませた。袖口の素材7枚の色を調整し、輪郭と不透明度を保持した。モーションと変形キーはv39と共通。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v40.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v39-v40-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v39-v40-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v39-v40-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v39-v40-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で画面ボタンから「あいさつ」を通常表示と約1.45倍の拡大表示で再生し、腕の上げ始めから待機に戻るまで確認した。v39の前回収録とv40の収録を同じ画角で並べ、約1.70秒の手の形で時刻を揃えた。

拡大表示では縫い目の下の白っぽい帯が弱まり、縫い目は暗い線として読める。約1.70秒の拡大収録画像から縫い目に沿って9箇所を測った。前腕側の帯のピークと近くの布の明度差は、9箇所の平均で24.63から8.34階調に減った。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち1.60〜1.80秒の7コマに画素差が出た。1.70秒の縫い目の測定位置は一致し、中心の平均明度は149.1から148.4、両縁の平均明度勾配は44.7から41.5階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv39と画素単位で一致した。

## 再生成

1. [v39の再生成手順](../nagi-fullbody-new-art-v3-tracking-v39/#再生成)でv39の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v39作業先> <v40作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v40.py <v39のruntime> <v40作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv40の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

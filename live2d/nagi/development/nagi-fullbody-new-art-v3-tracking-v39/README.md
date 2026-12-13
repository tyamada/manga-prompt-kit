# 瀬尾凪 全身原画v3 表情・追従試作v39

[v38](../nagi-fullbody-new-art-v3-tracking-v38/)を保全した。「あいさつ」の約1.70秒で、袖口下端の縫い目の上に残る淡い縁を、縫い目に沿って採取した布の陰影になじませた。素材7枚の袖口の色を調整し、不透明度と各素材の位置を保持した。変形キーとモーションはv38と共通。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v39.model3.json)
- [通常表示の通し比較](preview/vtube-studio/wave-v38-v39-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v38-v39-normal-170.png)
- [拡大表示の通し比較](preview/vtube-studio/wave-v38-v39-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v38-v39-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で画面ボタンから「あいさつ」を再生し、通常表示と約1.45倍の拡大表示で、腕の上げ始めから待機への復帰まで確認した。v38の前回収録とv39の収録を同じ画角で並べ、約1.70秒の手の形を基準に再生位置を揃えた。動画は無音。

約1.70秒の拡大収録画像で、縫い目の上の9列を近くの布と比較した。測定区間で布の明度を上回った量の最大値は、v38の6.7からv39の0.1階調になった。縫い目は暗い線として読める。通常表示では差は小さい。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち、1.60〜1.80秒の7コマに画素差があった。1.70秒の縫い目の測定位置は同じで、中心の平均明度は148.4から149.1、両縁の平均明度勾配は46.6から44.7階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv38と画素単位で一致した。

## 再生成

1. [v38の再生成手順](../nagi-fullbody-new-art-v3-tracking-v38/#再生成)でv38の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v38作業先> <v39作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回の書き出しではJavaヒープを `-Xmx8g` にした。
4. `python source/package_v39.py <v38のruntime> <v39作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv39の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

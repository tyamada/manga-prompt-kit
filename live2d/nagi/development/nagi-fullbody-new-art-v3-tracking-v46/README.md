# 瀬尾凪 全身原画v3 表情・追従試作v46

[v45](../nagi-fullbody-new-art-v3-tracking-v45/)を保全した。「あいさつ」の約1.70秒で、縫い目の前腕側に最も明るく残っていた箇所を布の陰影になじませた。VTube Studioの拡大フレームを素材に位置合わせして修正箇所を決め、そこから補正をなだらかに弱めた。素材7枚の狭い範囲で色が変わり、輪郭、不透明度、モーション、変形キーはv45と共通。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v46.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v45-v46-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v45-v46-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v45-v46-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v45-v46-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で「あいさつ」を画面ボタンから再生し、通常表示と約1.45倍の拡大表示で、腕の上げ始めから待機への復帰まで確認した。v45の前回収録とv46の収録を同じ画角に揃え、約1.70秒の手の形を基準に時刻を合わせた。

拡大画像の同じ9箇所で、縫い目の前腕側の帯のピークから近くの布の平均明度を引いた。v45で差が最も大きかった箇所は布より2.70階調明るく、v46の同じ箇所は約0.7階調暗かった。v46では測定した9箇所で帯の明度が布を上回る箇所はなく、縫い目は暗い線として読める。通常表示での変化は小さい。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち1.60〜1.80秒の7コマに画素差があった。1.70秒の縫い目の測定位置が一致し、中心の平均明度は147.6から147.4、両縁の平均明度勾配は38.55から38.45階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv45と画素単位で一致した。

## 再生成

1. [v45の再生成手順](../nagi-fullbody-new-art-v3-tracking-v45/#再生成)でv45の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v45作業先> <v46作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v46.py <v45のruntime> <v46作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv46の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

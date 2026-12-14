# 瀬尾凪 全身原画v3 表情・追従試作v44

[v43](../nagi-fullbody-new-art-v3-tracking-v43/)を保全した。「あいさつ」の約1.70秒で、袖口の縫い目の前腕側に残る淡い縁を、周囲の布になじませた。拡大画像で局所的に明るかった二つの箇所に補正範囲を絞った。素材5枚の色が変わり、輪郭、不透明度、モーション、変形キーはv43と共通。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v44.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v43-v44-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v43-v44-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v43-v44-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v43-v44-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で「あいさつ」を画面ボタンから再生し、腕の上げ始めから待機への復帰まで確認した。通常表示と約1.45倍の拡大表示で、v43の前回収録とv44の収録を同じ画角に揃え、約1.70秒の手の形で時刻を合わせた。

約1.70秒の拡大画像で、帯のピークが近くの布より明るい分を縫い目に沿って9箇所で測った。布より暗い場合は明るさの超過をゼロとした。平均は1.19から1.03階調、最大は3.45から2.69階調に下がった。変化は小さく、拡大でも薄い濃淡は残る。縫い目は暗い線として読める。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち、1.60〜1.77秒の5コマに画素差があった。1.70秒の縫い目の測定位置と中心の平均明度147.6は一致し、両縁の平均明度勾配は39.1から38.85階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv43と画素単位で一致した。

## 再生成

1. [v43の再生成手順](../nagi-fullbody-new-art-v3-tracking-v43/#再生成)でv43の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v43作業先> <v44作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v44.py <v43のruntime> <v44作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv44の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

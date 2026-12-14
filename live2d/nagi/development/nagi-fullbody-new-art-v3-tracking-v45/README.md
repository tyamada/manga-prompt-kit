# 瀬尾凪 全身原画v3 表情・追従試作v45

[v44](../nagi-fullbody-new-art-v3-tracking-v44/)を保全した。「あいさつ」の約1.70秒で、袖口の縫い目の前腕側にわずかに残る淡い縁を調整した。明るさが残る二つの箇所を、縫い目に沿う方向と縦断方向の両方で絞って抑えた。素材7枚の色が変わり、輪郭、不透明度、モーション、変形キーはv44と共通。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v45.model3.json)
- [通常表示の通し比較（無音）](preview/vtube-studio/wave-v44-v45-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v44-v45-normal-170.png)
- [拡大表示の通し比較（無音）](preview/vtube-studio/wave-v44-v45-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v44-v45-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で「あいさつ」を画面ボタンから再生し、通常表示と約1.45倍の拡大表示で、腕の上げ始めから待機への復帰まで確認した。v44の前回収録とv45の収録を同じ画角に揃え、約1.70秒の手の形を基準に時刻を合わせた。

拡大画像の同じ9箇所で、帯のピークが近くの布を上回る分を測った。布より暗い箇所をゼロとした平均は1.03から0.65階調に下がった。最大値は2.69から2.70階調と同程度で、局所的な淡さは残った。通常表示では差はわずかで、拡大表示でも縫い目は暗い線として読める。

Cubism Coreの640×960描画では「あいさつ」全83コマのうち1.60〜1.80秒の7コマに画素差があった。1.70秒の縫い目の測定位置と中心の平均明度147.6は一致し、両縁の平均明度勾配は38.85から38.55階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv44と画素単位で一致した。

## 再生成

1. [v44の再生成手順](../nagi-fullbody-new-art-v3-tracking-v44/#再生成)でv44の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v44作業先> <v45作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v45.py <v44のruntime> <v45作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv45の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

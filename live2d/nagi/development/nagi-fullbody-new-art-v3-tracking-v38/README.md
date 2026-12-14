# 瀬尾凪 全身原画v3 表情・追従試作v38

[v37](../nagi-fullbody-new-art-v3-tracking-v37/)を保全した。「あいさつ」の約1.70秒で、袖口下端の縫い目の上に点々と見える明るい縁を調整した。縫い目に沿って近傍の布から明るさを取得し、それを上回る明部を抑えた。変形キーとモーションはv37のまま使用した。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v38.model3.json)
- [VTube Studioの通常表示・通し比較](preview/vtube-studio/wave-v37-v38-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v37-v38-normal-170.png)
- [VTube Studioの拡大表示・通し比較](preview/vtube-studio/wave-v37-v38-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v37-v38-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で「あいさつ」を画面ボタンから再生し、腕の上げ始めから待機に戻るまで確認した。v37の前回収録とv38の収録を同じ画角で並べ、手の姿勢を手がかりに時刻を合わせた。動画は無音。通常表示では差は小さく、約1.45倍の拡大表示では縫い目の上の明るい点が目立ちにくくなり、縫い目自体は暗い線として見える。

Cubism Coreの640×960描画では、「あいさつ」全83コマのうち1.63〜1.80秒の6コマに変化が出た。1.70秒の縫い目の測定位置、中心の平均明度148.4、布面の測定領域の中央値はv37と一致した。周りに対する縫い目の局所明度差は25.33から25.58、両縁の平均明度勾配は51.0から46.6階調/pxになった。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv37と画素単位で一致した。

## 再生成

1. [v37の再生成手順](../nagi-fullbody-new-art-v3-tracking-v37/#再生成)でv37の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v37作業先> <v38作業先>` で袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0用のデータを書き出す。今回の書き出しではJavaヒープを `-Xmx8g` にした。
4. `python source/package_v38.py <v37のruntime> <v38作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPはv38の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

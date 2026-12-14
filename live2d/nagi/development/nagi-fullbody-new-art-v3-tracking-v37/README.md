# 瀬尾凪 全身原画v3 表情・追従試作v37

[v36](../nagi-fullbody-new-art-v3-tracking-v36/)を保全した。「あいさつ」の1.70秒付近で、袖口下端の縫い目の上に明るい縁が断続的に見えていた。縫い目に沿って上側の狭い帯をならし、隣接する布の明るさを基準に色を調整した。

- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v37.model3.json)
- [VTube Studioの通常表示・通し比較](preview/vtube-studio/wave-v36-v37-normal.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v36-v37-normal-170.png)
- [VTube Studioの拡大表示・通し比較](preview/vtube-studio/wave-v36-v37-zoom.mp4) · [約1.70秒の比較画像](preview/vtube-studio/wave-v36-v37-zoom-170.png)

## 確認結果

Windows版VTube Studio 1.35.10で、画面ボタンから両版の「あいさつ」を再生した。全身が入る通常表示と約1.45倍の拡大表示で、腕の上げ始めから待機への復帰まで比較した。v36には前回の実機収録を使用し、表示位置と倍率を微調整して、手の姿勢で時刻を揃えた。両動画は無音。拡大画像では、白い縁の途切れが目立ちにくくなり、縫い目自体の暗い線は読み取れる。

Cubism Coreの640×960描画では、「あいさつ」の全83コマのうち1.60〜1.80秒の7コマに画素差があった。1.70秒では、測定した縫い目の位置、中心の平均明度148.4、および布面の測定領域の中央値が一致した。縫い目の両縁の平均明度勾配はv36の53.8から51.0階調/pxになった。v35の41.3階調/pxを上回る。開始と待機復帰後の画像は一致し、「説明」「お礼」「重心移動」計272コマもv36と画素単位で一致した。

Windows版での確認に合わせ、v37のVTube Studio設定では未使用のスクリーンボタン番号を無効値にした。カメラ、マイク、物理キーボード、Mac版は今回の確認範囲外。

## 再生成

1. [v36の再生成手順](../nagi-fullbody-new-art-v3-tracking-v36/#再生成)でv36の作業先を用意する。
2. `python source/prepare_wave_cuff_highlight.py <v36作業先> <v37作業先>` を実行し、袖口の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCubism編集用CMO3とSDK 5.0形式を書き出す。今回の書き出しではJavaヒープを `-Xmx8g` にした。
4. `python source/package_v37.py <v36のruntime> <v37作業先> runtime` を実行する。編集用CMO3とVTube Studio用ZIPはv37の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

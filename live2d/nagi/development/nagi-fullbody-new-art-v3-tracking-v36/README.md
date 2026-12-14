# 瀬尾凪 全身原画v3 表情・追従試作v36

[v35](../nagi-fullbody-new-art-v3-tracking-v35/)を保全した。「あいさつ」の1.70秒を中心に、袖口下端の縫い目の縁を原画04に近づけた。固定画角の描画でテクスチャが線形補間される影響を見込み、線を挟む狭い帯の色を調整した。線の中心と周りの布面の明るさを照合し、不透明度は維持した。1.60〜1.80秒の7コマに、手の向きに合わせて補正を適用した。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の縫い目の縁の拡大比較](preview/wave-04-cuff-recovery-detail.jpg)
- [v35とv36の同じ画角の通し比較（無音）](preview/wave-v35-v36.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v36.model3.json)
- [縫い目の縁・明度・形の測定](preview/wave-04-cuff-recovery-verification.json) · [通し比較とほかの3動作の確認](preview/wave-return-verification.json)

固定画角の1.70秒で、縫い目の両縁の明度勾配はv35の41.30階調/pxから53.80階調/pxになった。原画04は55.64階調/px。線の中心の平均明度は149.40から148.40、周囲に対する局所明度差は26.67から25.57。布面の測定領域は全画素がv35と一致した。縫い目下端の0°と手首との接点を保った。これらの測定は640×960のCubism Core描画に基づく。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒の全13コマで、指を含む手の肌色マスク、手と手首の位置、肩・上腕袖の輪郭マスクがv35と一致した。ほかの3動作の全272コマは画素単位で一致した。原画04は1.70秒の照合姿勢。前後の重ね合わせは同じ画角で戻りの軌道を見るためのもの。

## Windows版VTube Studioでの確認

Windows版VTube Studio 1.35.10でv35とv36をそれぞれ読み込み、画面の「あいさつ」ボタンで腕の上げ始めから待機へ戻るまで再生した。全身が入る通常表示と、その約1.45倍の拡大表示でウィンドウ内を収録した。比較動画ではモデルの表示位置と倍率を揃え、Cubism Coreで描画した1.70秒の手の形に合うコマを基準に、収録のタイミングを合わせた。

| 表示倍率 | 通し比較（無音） | 約1.70秒の袖口 |
| --- | --- | --- |
| 通常 | [全身の動画](preview/vtube-studio/wave-v35-v36-normal.mp4) | [比較画像](preview/vtube-studio/wave-v35-v36-normal-170.png) |
| 約1.45倍 | [右腕を含む拡大動画](preview/vtube-studio/wave-v35-v36-zoom.mp4) | [比較画像](preview/vtube-studio/wave-v35-v36-zoom-170.png) |

通常表示で再生すると、縫い目の差は小さい。約1.70秒の拡大画像では、v36で縫い目の上側に細い明るい縁が見え、v35より線と布の境が読み取りやすい。近くで見ると、その明るい縁には短く途切れて見える箇所が残る。両倍率で袖口と手のつながり、および待機への復帰を確認した。

VTube Studio内の検証用コピーでは、未使用のスクリーンボタン番号を無効値に整え、画面ボタンを有効にした。リポジトリ内のモデルデータと設定はそのまま保存している。物理キー、カメラ、マイク、Mac版での再生は今回の検証範囲外。

## 再生成

1. [v35の再生成手順](../nagi-fullbody-new-art-v3-tracking-v35/#再生成)でv35の作業先を準備する。
2. `python source/prepare_wave_cuff_recovery.py <v35作業先> <v36作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv36を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v36作業先> <Cubismのapp> --base <v35モデルのフォルダー> --target <v36モデルのフォルダー> --return-phase --allow-peak-delta-px 0.05` を渡す。
5. `python source/verify_wave_cuff_recovery.py <v36作業先>` で重ね合わせと縫い目の測定を再生成する。CMO3と確認用ZIPはv36の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

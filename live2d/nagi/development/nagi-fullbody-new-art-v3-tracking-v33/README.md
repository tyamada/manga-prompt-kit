# 瀬尾凪 全身原画v3 表情・追従試作v33

[v32](../nagi-fullbody-new-art-v3-tracking-v32/)を保全した。「あいさつ」の1.70秒で袖口の明暗を原画04に近づけた。袖口下端の縫い目を位置合わせし、既存の線に沿って濃さを足した。手首に近い布面は原画04の平均的な明暗に寄せた。素材の不透明度と外形、手と指の描画を保ち、1.60〜1.80秒の7コマで補正の強さを増減させた。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の縫い目と陰影の拡大比較](preview/wave-04-cuff-tones-detail.jpg)
- [v32とv33の同じ画角の通し比較（無音）](preview/wave-v32-v33.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v33.model3.json)
- [袖口の明暗と形の測定](preview/wave-04-cuff-tones-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒の布面のRGB中央値は、原画04が (225, 216, 231)、v32が (221, 211, 228)、v33が (225, 215, 231)。各チャンネルの差の平均は4.00階調から0.33階調に減った。縫い目と周囲の局所明度差は、原画04の27.85階調に対し、v32の12.58階調からv33の20.67階調になった。縫い目の線は原画より淡さが残る。下端の縫い目の傾きは0°のままで、袖口と手首が接する外縁も一致した。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒の全13コマで、指を含む手の肌色マスク、手と手首の位置、肩・上腕袖の輪郭マスクがv32と一致した。ほかの3動作の全272コマは画素単位で一致した。原画04は1.70秒に対応し、前後のコマとの重ね合わせは同じ画角で手の軌道を見るためのもの。VTube Studioでの再生は未確認。

## 再生成

1. [v32の再生成手順](../nagi-fullbody-new-art-v3-tracking-v32/#再生成)でv32の作業先を準備する。
2. `python source/prepare_wave_cuff_tones.py <v32作業先> <v33作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv33を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v33作業先> <Cubismのapp> --base <v32モデルのフォルダー> --target <v33モデルのフォルダー> --return-phase --allow-peak-delta-px 0.05` を渡す。
5. `python source/verify_wave_cuff_tones.py <v33作業先>` で重ね合わせと色の測定を再生成する。CMO3と確認用ZIPはv33の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v34

[v33](../nagi-fullbody-new-art-v3-tracking-v33/)を保全した。「あいさつ」の1.70秒を中心に、袖口下端の縫い目から約2 px以内にある既存の暗い線を濃くした。周囲の陰影と色味、袖口の外形と傾き、手首の接点を保った。1.60〜1.80秒の7コマでは、手の向きに補正範囲を合わせ、前後に向かって補正を弱めた。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の縫い目の拡大比較](preview/wave-04-cuff-seam-detail.jpg)
- [v33とv34の同じ画角の通し比較（無音）](preview/wave-v33-v34.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v34.model3.json)
- [縫い目の濃さと形の測定](preview/wave-04-cuff-seam-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒では、縫い目と周囲の局所明度差をv33の20.67階調から26.94階調に調整した。原画04の27.85階調との差は0.91階調。縫い目の外側で採った布面のRGB中央値は両版とも (225, 215, 231) で、布面の測定領域内の最大RGB差は0階調だった。縫い目下端の傾きは0°、手首との接点の外縁もv33と一致。拡大すると原画のほうが線のエッジは明瞭に見える。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒の全13コマで、指を含む手の肌色マスク、手と手首の位置、肩・上腕袖の輪郭マスクがv33と一致した。全身の比較で1階調を超えて変化したのは1.63〜1.77秒の5コマ。ほかの3動作の全272コマは画素単位で一致した。原画04は1.70秒の照合姿勢で、前後のコマの重ね合わせは同じ画角で戻りの軌道を見るためのもの。VTube Studioでの再生は未確認。

## 再生成

1. [v33の再生成手順](../nagi-fullbody-new-art-v3-tracking-v33/#再生成)でv33の作業先を準備する。
2. `python source/prepare_wave_cuff_seam.py <v33作業先> <v34作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv34を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v34作業先> <Cubismのapp> --base <v33モデルのフォルダー> --target <v34モデルのフォルダー> --return-phase --allow-peak-delta-px 0.05` を渡す。
5. `python source/verify_wave_cuff_seam.py <v34作業先>` で重ね合わせと縫い目の測定を再生成する。CMO3と確認用ZIPはv34の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

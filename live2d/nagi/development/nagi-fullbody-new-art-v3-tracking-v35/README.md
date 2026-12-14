# 瀬尾凪 全身原画v3 表情・追従試作v35

[v34](../nagi-fullbody-new-art-v3-tracking-v34/)を保全した。「あいさつ」の1.70秒付近で、袖口下端の縫い目の中心を基準に両縁のぼけを抑えた。暗い線の中心と周りの布面を保護し、線から約0.7〜2.7 pxの範囲で明るさの立ち上がりを調整した。前後のコマでは手の向きに合わせ、適用の強さを徐々に戻した。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の縫い目の縁の拡大比較](preview/wave-04-cuff-edge-detail.jpg)
- [v34とv35の同じ画角の通し比較（無音）](preview/wave-v34-v35.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v35.model3.json)
- [縫い目の縁・明度・形の測定](preview/wave-04-cuff-edge-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒で、縫い目の両縁の明度勾配はv34の37.85階調/pxから41.30階調/pxになった。原画04は55.64階調/pxで、拡大すると線の縁の差は残る。線の中心の平均明度差はv34から0.80階調、周囲に対する局所明度差の変化は0.27階調。布面の測定領域は全画素がv34と一致した。縫い目下端の0°と手首との接点を保った。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒の全13コマで、指を含む手の肌色マスク、手と手首の位置、肩・上腕袖の輪郭マスクがv34と一致した。1階調を超えて変化したのは1.60〜1.80秒の7コマ。ほかの3動作の全272コマは画素単位で一致した。原画04は1.70秒の照合姿勢。前後の重ね合わせは同じ画角で戻りの軌道を見るためのもの。VTube Studioでの再生は未確認。

## 再生成

1. [v34の再生成手順](../nagi-fullbody-new-art-v3-tracking-v34/#再生成)でv34の作業先を準備する。
2. `python source/prepare_wave_cuff_edge.py <v34作業先> <v35作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv35を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v35作業先> <Cubismのapp> --base <v34モデルのフォルダー> --target <v35モデルのフォルダー> --return-phase --allow-peak-delta-px 0.05` を渡す。
5. `python source/verify_wave_cuff_edge.py <v35作業先>` で重ね合わせと縫い目の測定を再生成する。CMO3と確認用ZIPはv35の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

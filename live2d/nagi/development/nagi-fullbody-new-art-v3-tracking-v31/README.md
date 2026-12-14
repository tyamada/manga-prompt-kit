# 瀬尾凪 全身原画v3 表情・追従試作v31

[v30](../nagi-fullbody-new-art-v3-tracking-v30/)を保全した。「あいさつ」の1.70秒に残っていた手首と袖口の接点の角を、原画04のなだらかな外縁を参考に整えた。手首に続く袖口の外側だけを内側へ寄せ、袖の下部へ向かって補正を弱めた。指と手首の肌色領域を保護し、前後のコマそれぞれの手の向きに合わせて1.60〜1.80秒の7コマに適用した。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の手首と袖口の接点の拡大](preview/wave-04-wrist-join-detail.jpg)
- [v30とv31の同じ画角の通し比較（無音）](preview/wave-v30-v31.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v31.model3.json)
- [手首と袖口の局所測定](preview/wave-04-wrist-join-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒の袖口外縁で、上下に隣接する画素行のX位置の最大差が4 pxから2 pxになった。接点を手首の位置に合わせて丸めたため、固定画角での袖口周辺全体の原画との平均輪郭差は2.46 pxから2.86 pxになった。原画04の袖口と手首の傾きの差は残る。原画04は1.70秒に対応し、前後の重ね合わせは手の軌道を確認するためのもの。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒の全13コマで、手の肌色マスク、手の中心、手首位置、肩・上腕袖の輪郭マスクがv30と一致した。変更は1.60〜1.80秒の7コマに収まり、ほかの3動作の全272コマはv30と画素単位で一致した。VTube Studioでの再生は未確認。

## 再生成

1. [v30の再生成手順](../nagi-fullbody-new-art-v3-tracking-v30/#再生成)でv30の作業先を準備する。
2. `python source/prepare_wave_wrist_join.py <v30作業先> <v31作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv31を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v31作業先> <Cubismのapp> --base <v30モデルのフォルダー> --target <v31モデルのフォルダー> --return-phase --allow-peak-delta-px 0.15` を渡す。
5. `python source/verify_wave_wrist_join.py <v31作業先>` で重ね合わせと局所の測定を再生成する。CMO3と確認用ZIPはv31の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

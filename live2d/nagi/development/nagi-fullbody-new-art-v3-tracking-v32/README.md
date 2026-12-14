# 瀬尾凪 全身原画v3 表情・追従試作v32

[v31](../nagi-fullbody-new-art-v3-tracking-v31/)を保全した。「あいさつ」の1.70秒付近で、袖口下端の縫い目の高さを原画04に合わせて調整した。縫い目の外側を少し下げ、内側を持ち上げ、手首に接する上端と袖口の外縁を保った。前後のコマでは手の向きに合わせて補正を回し、1.60〜1.80秒の7コマで強さを増減させた。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の縫い目の傾きの拡大比較](preview/wave-04-cuff-tilt-detail.jpg)
- [v31とv32の同じ画角の通し比較（無音）](preview/wave-v31-v32.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v32.model3.json)
- [傾きと手首位置の測定](preview/wave-04-cuff-tilt-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒で、袖口下端の縫い目の左右の測定点を結ぶ線は、画面右下がりの15.52°から0°になり、原画04の測定値と一致した。測定点は各端の3列で縫い目の高さを求め、その中央値を採った。角度は640×960の描画上の値。袖口の上端を含む外形と、前回ならした接点の最大段差2 pxはv31と一致した。陰影と線の濃さには原画との差が残る。

Cubism Coreで「あいさつ」の全83コマを描画した。1.57〜1.97秒の全13コマで、手の肌色マスク、手の中心、手首位置、肩・上腕袖の輪郭マスクがv31と一致した。ほかの3動作の全272コマは画素単位で一致した。原画04は1.70秒の照合姿勢で、前後のコマとの重ね合わせは同じ画角で戻りの軌道を確認するためのもの。VTube Studioでの再生は未確認。

## 再生成

1. [v31の再生成手順](../nagi-fullbody-new-art-v3-tracking-v31/#再生成)でv31の作業先を準備する。
2. `python source/prepare_wave_cuff_tilt.py <v31作業先> <v32作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv32を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v32作業先> <Cubismのapp> --base <v31モデルのフォルダー> --target <v32モデルのフォルダー> --return-phase --allow-peak-delta-px 0.05` を渡す。
5. `python source/verify_wave_cuff_tilt.py <v32作業先>` で重ね合わせと傾きの測定を再生成する。CMO3と確認用ZIPはv32の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

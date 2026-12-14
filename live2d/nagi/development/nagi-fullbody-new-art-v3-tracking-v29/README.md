# 瀬尾凪 全身原画v3 表情・追従試作v29

[v28](../nagi-fullbody-new-art-v3-tracking-v28/)を保全し、「あいさつ」の1.70秒付近で、原画04に合わせて五指の先と指の間の形を整えた。手のひらと手首に固定点を置き、袖口の側面と下端を手首より下で調整した。1.60〜1.80秒の7コマで補正の強さを増減させ、モーションキーは保った。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の原画・v28・v29と指・袖口の拡大](preview/wave-04-fingers-cuff-detail.jpg)
- [同じ画角の通し比較（無音）](preview/wave-v28-v29.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v29.model3.json)
- [指・袖口・手首の測定](preview/wave-04-fingers-cuff-verification.json) · [通し再生とほかの3動作の検証](preview/wave-return-verification.json)

1.70秒の原画04との平均輪郭差は、指の肌色領域で3.05 pxから1.39 px、袖口周辺で5.11 pxから3.75 pxになった。指先の曲がり方と袖口上端の段には原画との差が残る。原画04は1.70秒の照合姿勢。ほかの時刻の重ね合わせは、同じ画角で手の軌道を見るためのもの。

Cubism Coreで「あいさつ」の全83コマを確認した。1.57〜1.97秒で、v28との手首の測定差は最大0.5 px、手の肌色領域の中心差は最大1.8 px。1.70秒の手首は (219, 301) pxで一致。肩・上腕袖を含む測定範囲の輪郭マスクの差は、1.70秒で0画素、比較区間全体で最大3画素だった。ほかの3動作の全272コマはv28と画素単位で一致した。VTube Studio実機での再生は未確認。

## 再生成

1. [v28の再生成手順](../nagi-fullbody-new-art-v3-tracking-v28/#再生成)でv28の作業先を準備する。
2. `python source/prepare_wave_fingers_cuff.py <v28作業先> <v29作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv29を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v29作業先> <Cubismのapp> --base <v28モデルのフォルダー> --target <v29モデルのフォルダー> --return-phase` を渡す。
5. `python source/verify_wave_fingers_cuff.py <v29作業先>` で重ね合わせと測定を再生成する。CMO3と確認用ZIPはv29の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

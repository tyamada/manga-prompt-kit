# 瀬尾凪 全身原画v3 表情・追従試作v61

[v60](../nagi-fullbody-new-art-v3-tracking-v60/)を保全し、「お礼」の1.233秒で原画「お礼03」より広く見えていた耳の肌色の範囲を調整した。

- [同じ画角の通し比較（左 v60、右 v61）](preview/v60-v61-bow.mp4)
- [原画「お礼03」との耳の拡大比較](preview/bow03-ear-width.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v61.model3.json)

## 修正内容

1.233秒で耳が見える範囲を原画と照合し、v60の耳の輪郭の中心を支点に横幅を詰めた。縦幅と配置キーを保ち、耳とクリッピングの形を一緒に調整した。頭を下げ切る前と起き上がりの途中では、補正量がなだらかに増減するようにした。

## 確認結果

1.233秒の肌色の面積は画面左で83 → 60画素（原画61）、画面右で77 → 52画素（原画53）。肌色の中心の移動量は左0.11 px、右0.13 pxだった。耳は左右それぞれ一つの連続した輪郭として確認できた。

Cubism Coreで0〜2.667秒の161点を比較した。両肩の外縁と目元はv60と全点で画素単位で一致し、裾の高さと左右の靴底座標の差は0 px。モーションはv60と同一で、2.333秒に開始時と同じ待機姿勢に戻った。

## 再生成

1. [v60の再生成手順](../nagi-fullbody-new-art-v3-tracking-v60/#再生成)でv60の作業先を用意する。
2. `python source/prepare_bow_ear_width.py <v60作業先> <v61作業先>` で耳の横幅のキーを追加する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v61.py <v60のruntime> <v61作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_ear_width.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、耳の拡大と測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

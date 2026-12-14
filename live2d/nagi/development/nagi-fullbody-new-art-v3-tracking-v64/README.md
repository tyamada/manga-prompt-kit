# 瀬尾凪 全身原画v3 表情・追従試作v64

[v63](../nagi-fullbody-new-art-v3-tracking-v63/)を保全し、「お礼」の起き上がりにあたる1.933秒付近で、両肩から上腕袖の張り出しを原画「お礼04」に近づけた。

- [同じ画角の通し比較（左 v63、右 v64）](preview/v63-v64-bow.mp4)
- [原画「お礼04」との重ね合わせ](preview/bow04-shoulder-overlay.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v64.model3.json)

## 修正内容と確認

画面右の張り出しを重点的に、左右の肩から上腕袖を内側へ寄せた。補正範囲は袖とその付け根に絞り、肩の上に見える髪や袖の下に分かれて見える毛束に補正が及ばないようにした。前後の姿勢で補正量をなだらかに変えた。

640×960の固定画角で上腕袖の輪郭を測った。原画との最大差は、画面右で8.00 → 2.00 px、画面左で5.83 → 1.00 pxに縮まった。

Cubism Coreで0〜2.667秒の161点を比較した。0.433秒と0.800秒の肩の修正を含む全身描画はv63と一致した。耳・目元と後ろ髪の下端は全区間で画素単位で一致し、裾の高さと左右の靴底座標の差は0 px。2.333秒に開始時と同じ待機姿勢へ戻った。

## 再生成

1. [v63の再生成手順](../nagi-fullbody-new-art-v3-tracking-v63/#再生成)でv63の作業先を用意する。
2. `python source/prepare_bow_return_shoulders.py <v63作業先> <v64作業先>` で両肩と上腕袖を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v64.py <v63のruntime> <v64作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_return_shoulders.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

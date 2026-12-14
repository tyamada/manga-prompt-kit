# 瀬尾凪 全身原画v3 表情・追従試作v110

[v109](../nagi-fullbody-new-art-v3-tracking-v109/)の[全モーション原画照合](../nagi-fullbody-new-art-v3-tracking-v109/art-comparison/)を基に、「説明」の0.77秒付近を調整した。右手を差し出す途中で指の間が浅く見え、ひじ下の後ろ髪の先端が原画より短くまとまっていた。時刻指定原画から指先と毛先の輪郭を合わせ、前後のコマにはその姿勢に沿って補正を配分した。袖口と手首は補正範囲から外した。

- [0.77秒の原画との重ね合わせ](preview/explain-077.jpg)
- [腕を差し出し始めてから待機に戻るまでの比較（左 v109、右 v110、無音）](preview/v109-v110-explain.mp4)
- [0.63〜0.90秒のコマ送り比較](preview/explain-transition.jpg)
- [確認範囲と測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v110.model3.json)

## 確認結果

Cubism Coreで、動作前後の待機を含む109コマを同じ画角で比較した。変更は0.667〜0.867秒の7コマに収まり、開始・終了の待機姿勢と全コマの靴の領域は画素単位で一致した。手首まわりとモーション曲線を保ち、指先の描き替えは0.767秒のコマに限定した。残る4動作の全363コマと顔向き5方向の静止画はv109と画素単位で一致した。

0.767秒の原画に対する平均RGB差（0〜255階調）は、指先で11.21から7.25に、ひじ下の後ろ髪で27.71から9.50に減った。0.90秒の毛先には短い切れ込みが残る。v110のVTube Studio実機確認は未実施。

## 再生成

1. [v107の再生成手順](../nagi-fullbody-new-art-v3-tracking-v107/#再生成)でモデル生成用の作業先を準備する。
2. [v109の原画比較](../nagi-fullbody-new-art-v3-tracking-v109/art-comparison/#再生成)で固定画角の書き出しを用意する。
3. `python source/prepare_v110.py <v107作業先> <v86作業先>/explain-023-registered.png <v110作業先>` を実行する。
4. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g` を使う。
5. `python source/package_v110.py <v109のruntime> <v110作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
6. `python source/verify_v110.py <v109比較の描画出力先> <v86作業先>/explain-023-registered.png runtime <v110作業先> <描画クラスのフォルダー> <Cubismのapp>` を実行する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

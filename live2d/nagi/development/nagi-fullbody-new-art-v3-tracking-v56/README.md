# 瀬尾凪 全身原画v3 表情・追従試作v56

[v55](../nagi-fullbody-new-art-v3-tracking-v55/)を保全し、「お礼」の最も深く頭を下げる姿勢で、原画「お礼03」に合わせて両目を閉じるようにした。

- [全身と目元を同じ画角で並べた通し比較（左 v55、右 v56）](preview/v55-v56-bow.mp4)
- [原画「お礼03」と目の開閉の拡大比較](preview/eye-comparison.jpg)
- [検証結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v56.model3.json)

## 動作

0.933秒から閉じ始め、1.233秒の最深姿勢で閉眼する。1.567秒に起き上がり始めてから開き、1.933秒で元の開き方に戻る。通常の左右の開閉入力と独立した `ParamNagiBowEyeClose`（範囲0〜1、既定値0）を使った。お礼の閉眼は左右に同時に効き、値が0に戻ったあとは左右それぞれの開閉入力が効く。

## 確認

Cubism Coreで0〜2.667秒の161点を比較した。閉眼時は白目と虹彩が消え、開き始めから開眼まで確認できた。v55で修正した襟・肩・前髪を含む目元以外の描画に差はなかった。裾の高さと左右の靴底座標は全区間で一致し、袖・胴・後ろ髪および太ももの横線は再発しなかった。2.333秒から開始時と同じ待機に戻った。今回の再生確認はCubism Coreで行った。

## 再生成

1. [v55の再生成手順](../nagi-fullbody-new-art-v3-tracking-v55/#再生成)でv55の作業先を用意する。
2. `python source/prepare_bow_eyes.py <v55作業先> <v56作業先>` で閉眼パラメータを追加する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v56.py <v55のruntime> <v56作業先> runtime` で「お礼」に閉眼のカーブを追加し、ランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_eyes.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画、目元の拡大と測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v67

[v66](../nagi-fullbody-new-art-v3-tracking-v66/)を保全し、[「左右の重心移動」v66の全区間比較](../nagi-fullbody-phase-2-5/shift-v66/)で残った袖と手の内側からスカート脇にかけての細いすき間を原画に合わせた。

- [同じ画角の通し比較（左 v66、右 v67）](preview/v66-v67-shift.mp4)
- [0.500秒・画面左と「重心移動01」](preview/shift-01-overlay.jpg)
- [0.933秒・画面右と「重心移動02」](preview/shift-02-overlay.jpg)
- [検証結果](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v67.model3.json)

## 修正内容

原画と同じ色を持つ切り出し元でも、SDKランタイムで描画すると袖脇の縁に位置と濃さの差が残った。固定画角で v66 と原画の画素差を取り、袖と手の内側からスカート脇にかけて、縁の色とアルファを局所的に調整した。周辺のコマは隣接姿勢の画像上の動きに沿って補正を移し、対象時刻から離れるにつれて補正量を減らした。

## 確認結果

Cubism Coreで0〜3.400秒の205コマを60 fpsで比較した。両足の靴底の縦横座標と裾の高さは全コマでv66との差が0 px。固定画角のY528より下は画素単位で一致し、3.067秒に開始と同じ待機画面へ戻った。モーションデータはv66と同一。

袖脇の狭い範囲で、半透明の縁を含む隙間の幅の原画との差は、0.500秒で平均0.212 → 0.206 px、0.933秒で平均0.223 → 0.170 px。0.500秒の改善は小さく、袖・手を含む広めの範囲の二値輪郭には平均2.95 → 3.04 pxの差が残る。VTube Studioでの再生は今回の確認範囲外。

## 再生成

1. [v66の再生成手順](../nagi-fullbody-new-art-v3-tracking-v66/#再生成)でv66の作業先を用意する。
2. [v66の重心移動比較](../nagi-fullbody-phase-2-5/shift-v66/#再生成)を実行し、作業先の `shift-v66-audit.rgb` を得る。
3. `python source/prepare_shift_gaps.py <v66作業先> <shift-v66-audit.rgb> <v67作業先>` で補正を適用する。
4. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
5. `python source/package_v67.py <v66のruntime> <v67作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
6. `python source/verify_shift_gaps.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較・重ね合わせ・測定値を生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

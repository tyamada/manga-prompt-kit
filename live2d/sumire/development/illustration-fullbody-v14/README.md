# 折原すみれ 全身原画版 v14

[全身原画版v13](../illustration-fullbody-v13/README.md)（`ec8255a73bb4dc7b5a9e61fb93e3991e6e5e1cdc`）のおじぎを改修した。v13で作った前傾・深い礼・起き上がりの全身原画から、頭頂、眼鏡、襟、両腕、腰帯、スカートの形が一緒に変わる姿勢を組み込んだ。両靴は既存の固定メッシュを使用し、原画の裾から見える太ももを既存の脚の外形につないだ。

- [v13・v14の24 fps比較動画](preview/sumire-v13-v14-bow-comparison.mp4) · [入り・深い礼・起き上がり・正面の拡大比較](verification/bow-seams-before-after.jpg)
- [編集用CMO3](source/sumire-illustration-v14.cmo3) · [VTube Studio用SDK 5.0 ZIP](sumire-illustration-v14-sdk50.zip) · [ランタイム入口](runtime/sumire-illustration-v14/sumire-illustration-v14.model3.json)
- [前傾原画](../illustration-fullbody-v13/art/bow-02.png) · [深い礼の原画](../illustration-fullbody-v13/art/bow-03.png) · [起き上がりの原画](../illustration-fullbody-v13/art/bow-04.png) · [利用条件](LICENSE.md)

## 実装

既存モデルの正面姿勢を入り・戻りの基準とし、姿勢原画間の首、肩、袖口、腰帯、裾の位置を合わせて中間描画を作った。CMO3には34個のArtMeshを収録した。追加した `ParamSumireBowArt`（既定値0、範囲0〜35）が原画の表示を切り替え、0と35では通常の顔・体に戻る。深い礼では描き下ろしの頭頂と、下を向いた顔・眼鏡を同じ原画で表示する。おじぎ中の顔は原画の表情に従う。

両脚は膝より上の重なりで原画とつないだ。顔と胴体の通常リグ、あいさつ・紹介と既存紹介モーションを継承した。VTube Studioでは `PoliteBow` または `FullBodyGestures` で再生する。[位置合わせの座標](source/bow-control-points.tsv) · [ArtMeshと原画対応](source/bow-cels.tsv)

## 検証

Cubism Coreでv13とv14を、頭頂から靴まで入る同じ画角、24 fpsで94フレームずつ描画した。v14は最深部で頭頂と前に倒れた肩が見え、前傾・起き上がり・正面で裾と脚の重なりを拡大確認した。靴の検査範囲の画素は全フレームで一致した。終了時の正面姿勢は、v14自身の開始時とv13の開始時の両方に画素単位で一致した。[測定要約](verification/core-return.json) · [フレーム別測定](verification/frame-motion.tsv)

大きく輪郭が変わる中間姿勢では、髪の線と裾の陰影に短い変化が残る。比較動画とフレーム別測定には、その区間も収録した。

Windows Steam版VTube Studio 1.35.10で最終ランタイムを読み込み、全身画角で `PoliteBow` を再生した。公式APIの73測定点で29種類の原画パラメータ値を観測した。再生開始から4.35秒以降の全24測定点では、原画パラメータ、顔XYZ、体Z、口の開きがいずれも0だった。実カメラ・マイクの追従は今回の計測対象外とした。[VTube Studio測定CSV](verification/vts-bow.csv) · [測定要約](verification/vts-bow.json)

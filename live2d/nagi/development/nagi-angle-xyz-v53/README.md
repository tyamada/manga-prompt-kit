# 瀬尾凪 顔角度XYZ v53（「あいさつ」の上腕側の袖・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v53-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v53-gestures/nagi-v53-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v53.cmo3)

[v52](../nagi-angle-xyz-v52/)で確認した、約0.80秒の肘のすぐ上の折れを調整しました。「あいさつ」中だけ上腕側の袖の3頂点に変形を加え、斜めの境界に集中していた曲がりを周囲の三角形に分散しています。モーションとテクスチャはv52と共通です。

- [波音リツ音声付きの比較](nagi-v52-v53-wave-upper-elbow-ritsu-comparison.mp4)は左がv52、右がv53です。画角、音声と動きのタイミングを揃え、腕を上げ始めてから待機に戻るまでを収録しています。
- [約0.80秒と約1.00秒の拡大比較](nagi-v52-v53-wave-upper-elbow-detail.png)は上段が約0.80秒、下段が約1.00秒です。上腕側の袖で同じ境界をまたぐ線の角度差は約31°から10°に減りました。
- Cubism Coreで通し再生を確認しました。肘と袖口の位置と前腕の長さを保ち、約1.00秒でも上げ切り用の袖の不透明度は0%でした。VTube Studioでの実機再生と実カメラ入力は未確認です。

動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)

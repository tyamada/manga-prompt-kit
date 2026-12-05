# 瀬尾凪 顔角度XYZ v47（「あいさつ」の肘と毛先・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v47-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v47-gestures/nagi-v47-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v47.cmo3)

[v46のAPI確認画像](../nagi-angle-xyz-v46/nagi-v46-vts-api-tracking.png)で「あいさつ」の右肘の下に見えた細い線を、パーツ別の描画で切り分けました。原因は袖の後ろからのぞく横髪 `Right_Arm_Side_Hair` の毛先でした。既存の `ParamWaveGatherR` に連動させ、腕を上げる途中と下ろす途中に毛先が袖の裏へ収まるようにしました。テクスチャとモーションはv46と同じものを使い、v46を別版として保存しています。

- [同じ画角・波音リツ音声付きの比較（約2.8秒）](nagi-v46-v47-wave-hair-ritsu-comparison.mp4)は左がv46、右がv47です。上げ途中は約0.8秒、下ろし途中は約2.1秒です。
- [前回と同じAPI入力値での拡大比較](nagi-v46-v47-wave-hair-detail.png)で、右肘の下に見えていた毛先が袖の裏に収まったことを確認しました。Cubism Coreで通し再生391フレームを比較し、画素差は2回の「あいさつ」の途中64フレームに限られました。
- VTube StudioのAPIから「あいさつ」の単独再生と途中で「説明」への切り替えを行いました。全114サンプルでテストし、片目閉じと開口が動作中に反応すること、切り替え後にあいさつ専用の値が0になること、再生終了後に腕と手首が待機時の値へ戻ることを確認しました。実カメラ・マイク入力は未確認です。

動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)

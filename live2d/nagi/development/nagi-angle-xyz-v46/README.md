# 瀬尾凪 顔角度XYZ v46（「説明」の前腕と毛先・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v46-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v46-gestures/nagi-v46-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v46.cmo3)

「説明」で右手を差し出した姿勢をパーツごとに描画したところ、前腕の袖の下に見える細い線は、画面左の横髪の毛先 `Right_Arm_Side_Hair` でした。v46では「説明」の既存パラメータ `ParamPresentReachR` に合わせ、毛先が袖の裏へ収まるよう変形キーを追加しました。既存のテクスチャ、描画順、各モーションを引き継ぎ、v45を別版として保存しています。

- [波音リツの音声付き比較（約2.7秒）](nagi-v45-v46-forearm-ritsu-comparison.mp4)は左がv45、右がv46です。同じ画角と時刻で全身と袖を並べました。約0.35秒から「説明」が始まり、約1.07秒の[袖下の拡大比較](nagi-v45-v46-forearm-detail.png)で線の有無が見やすくなります。
- VTube Studioで画面ボタン2を使い、手を差し出す途中、保持、待機へ戻るまでの髪・前腕・袖口を確認しました。[VTube Studioでの確認画像](nagi-v46-present-vts.jpg)
- Cubism Coreで通し再生の391フレームを比較し、画素差は「説明」の42フレームに限られました。

動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)

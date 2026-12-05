# 瀬尾凪 顔角度XYZ v43（「お礼」のあごと髪・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v43-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v43-gestures/nagi-v43-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v43.cmo3)

[全身ポーズ資料 v1](../nagi-joint-pose-art-v1/nagi-joint-bow.png)の起き上がりを参考に、「お礼」の前傾に小さなうなずきと毛先の遅れを加えました。上体の前傾が先に深まり、開始から約0.85秒でうなずき、約0.92秒で毛先の変形が最大になります。上体が起きる間にあごが上がり、毛先は小さく揺れ戻って待機姿勢に収まります。v42は別版として保存しています。

| 追加パラメータ | 既定値 | 範囲 |
| --- | ---: | ---: |
| `ParamBowHead` | 0 | 0〜1 |
| `ParamBowHair` | 0 | −1〜1 |

- [波音リツの音声付き比較（約2.7秒）](nagi-v42-v43-bow-follow-ritsu-comparison.mp4)は左がv42、右がv43です。約0.35秒から「お礼」が始まります。[約1.57秒の拡大比較](nagi-v42-v43-bow-follow-detail.png)で起き上がり途中のあごと毛先を見比べられます。
- VTube Studioで開発版の画面ボタン3を個別に再生し、あごと襟、髪と袖の重なりを待機姿勢へ戻るまで確認しました。[VTube Studioでの確認画像](nagi-v43-bow-vts.jpg)
- Cubism Coreで同じ入力の391フレームを比較し、画素差を確認したのは「お礼」の43フレームです。足元は全フレームで一致しました。実カメラ・マイク入力は未確認です。

動画音声は VOICEVOX:波音リツです。[利用条件・クレジット](../../LICENSE.md)

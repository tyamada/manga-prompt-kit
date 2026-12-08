# 三輪くるみ 全身原画版の制作履歴

各版の変更点、描画比較、当時の検証範囲を収録しています。配布モデルは [v12](illustration-fullbody-v12/README.md) と [v38](illustration-fullbody-v38/README.md) を参照してください。v37のモデルと編集原本は [v38を再生成するための入力](illustration-fullbody-v38/source/README.md) として収録しています。

[利用条件と音声クレジット](illustration-fullbody-history-license.md)

- [v1 （開発用）](illustration-fullbody-v1/README.md)
- [v2 （開発用）](illustration-fullbody-v2/README.md)
- [v3 （開発用）](illustration-fullbody-v3/README.md)
- [v4 （開発用）](illustration-fullbody-v4/README.md)
- [v5 （開発用）](illustration-fullbody-v5/README.md)
- [v6 （開発用）](illustration-fullbody-v6/README.md)
- [v7 （開発用）](illustration-fullbody-v7/README.md)
- [v8 （開発用）](illustration-fullbody-v8/README.md)
- [v9 （開発用）](illustration-fullbody-v9/README.md)
- [v10 ガッツポーズ・重心移動・笑顔のあいさつ](illustration-fullbody-v10/README.md)
- [v11 待機の全身原画差し替え](illustration-fullbody-v11/README.md)
- [v13 （表情補間の開発版）](illustration-fullbody-v13/README.md)
- [v14 （頭の左右・開発用）](illustration-fullbody-v14/README.md)
- [v15 （頭と首の左右変形を修正）](illustration-fullbody-v15/README.md)
- [v16 （v14の左右中間原画をパーツ化）](illustration-fullbody-v16/README.md)
- [v17 （左右向きの連続キーフォーム）](illustration-fullbody-v17/README.md)
- [v19 （左右向き試作）](illustration-fullbody-v19/README.md)
- [v20 （顔の左右向きと髪）](illustration-fullbody-v20/README.md)
- [v21 （横髪と耳の重なり）](illustration-fullbody-v21/README.md)
- [v22 （左右向きの目・輪郭・耳）](illustration-fullbody-v22/README.md)
- [v23 （横髪と後ろ髪の継ぎ目）](illustration-fullbody-v23/README.md)
- [v24 （前髪の継ぎ目と口位置）](illustration-fullbody-v24/README.md)
- [v25 （右斜め原画の組み込み試作）](illustration-fullbody-v25/README.md)
- [v26 （手のあいさつ・紹介）](illustration-fullbody-v26/README.md)
- [v27 （手の大きさ・前腕の幅）](illustration-fullbody-v27/README.md)
- [v28 （肘の切り出しと手首の戻り）](illustration-fullbody-v28/README.md)
- [v29 （あいさつの開始に中間原画を追加）](illustration-fullbody-v29/README.md)
- [v30 （あいさつの中間コマ）](illustration-fullbody-v30/README.md)
- [v31 （あいさつから標準姿勢に戻る中間コマ）](illustration-fullbody-v31/README.md)
- [v32](illustration-fullbody-v32/README.md)
- [v33](illustration-fullbody-v33/README.md)
- [v34](illustration-fullbody-v34/README.md)
- [v35](illustration-fullbody-v35/README.md)
- [v36](illustration-fullbody-v36/README.md)
- [v37](illustration-fullbody-v37/README.md)

v18の作業フォルダーに残る参照画像は、v14で生成した[左右向き5姿勢の全身原画](illustration-fullbody-v14/source/yaw-reference.png)と同一です。この参照原画は v14 の制作記録に掲載しています。

<a name="v10-v11-vts-check"></a>

## v10・v11のVTube Studio実機確認

2026年12月8日（JST）に、macOSのSteam版 VTube Studio 1.35.10 に各版の公開ZIPを導入しました。両版とも頭頂から靴までを同じ倍率・位置で表示し、公式APIからモーションを1回ずつ再生しました。再生前と、設定上の終了時刻から約0.85～1.6秒後の Live2D パラメーターを記録しました。カメラ・マイクによる追従は今回の確認範囲外です。

### 待機中の重心移動

| 版 | 1サイクル | 作画と実機での表示 |
| --- | ---: | --- |
| v10 | 4.75秒 | 接地をそろえた3枚の全身原画に、画像補間で作った中間6枚を追加。実機では通常表示を除く9つの原画選択値を観測しました。 |
| v11 | 3.80秒 | 中央・左右への途中と決め姿勢を個別に描いた全身原画に差し替え。実機では通常表示を除く6つの原画選択値を観測し、全身の輪郭が姿勢ごとに切り替わることを画面で確認しました。 |

いずれも中央から左右に重心を移し、終了後は通常の待機表示に戻りました。v11の左寄り3姿勢に残る靴の中心間隔の最大6 px差は、制作時の原画の計測値です。

### 再生後の通常表示

| モーション | v10 | v11 |
| --- | --- | --- |
| Guts Pose | 復帰（1.95秒） | 復帰（1.80秒） |
| Idle Weight Shift | 復帰（4.75秒） | 復帰（3.80秒） |
| Smiling Greeting | 復帰（1.83秒） | 復帰（1.65秒） |

追加された3種では、再生中に変化した原画選択パラメーター `ParamKurumiPoseArt` が全試行で通常表示の値 `0` に戻りました。

既存8種（Introduction、Brow expression check、Wave、Point、Palm、Bow、Illustration Introduction、Head Turn）も、両版で再生を確認しました。終了後は動作を制御するパラメーターが再生前の値に戻り、差が残ったのは通常待機ループで動く呼吸パラメーター `ParamBreath` の位相だけでした。

[実機計測記録（試験したモーション、各版のZIPのSHA-256、取得値）](illustration-fullbody-v10-v11-vts-check.json)

# 瀬尾凪 顔角度XYZ v30（自己紹介の微笑み）

[VTube Studio用モデルZIP](nagi-v30-vtube-studio-sdk50.zip) · [VTube Studioへの導入手順](VTube-Studio.md) · [波音リツの音声付き v29・v30 比較](nagi-v29-v30-greeting-smile-comparison.mp4) · [紹介ショート用 model3.json](runtime/nagi-angle-xyz-v30.model3.json) · [VTube Studio用 SDK 5.0 model3.json](runtime-vts-sdk50/nagi-v30-sdk50.model3.json) · [基準のv29](../nagi-angle-xyz-v29/)

「瀬尾凪です」に向けて約0.92秒から口角を上げ、約0.11〜0.15秒遅れて目元をやわらげます。口角は発話中に0.49〜0.56程度を保ち、約2.1秒から0.6秒ほどかけてv29の表情カーブに合流します。末尾の微笑みなど、これ以外の表情はv29から引き継いでいます。

紹介ショートには `GreetingSmile` を選択します。変更は `ParamMouthSmile`、`ParamEyeLSmile`、`ParamEyeRSmile` の3曲線です。口の開閉・口幅、目の開閉・視線と、顔や体の角度の曲線は同一です。モデルの変形キーとテクスチャはv29を引き継ぎ、編集元は[v29のCMO3](../nagi-angle-xyz-v29/nagi-angle-xyz-v29.cmo3)です。[モーション生成スクリプト](build-greeting-smile.py)

比較動画は左がv29、右がv30です。同じ画角と音声で13秒の動画を作成し、全781フレームのうち約0.92〜2.72秒の109フレームで描画差を確認しました。約1.4秒の開口、約2.0秒の閉口に微笑みの違いが出ます。音声クレジットは **VOICEVOX:波音リツ** です。[音声合成クエリ](narration-v2-accent-preview-3-query.json) · [VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材と動画の利用条件](../../LICENSE.md)

Steam版 VTube Studio 1.35.10でSDK 5.0版を読み込み、`MouthSmile → ParamMouthSmile` と `MouthOpen → ParamMouthOpenY` を使って、正面と左右±8度で、微笑みの有無それぞれに同じ発話カーブ・まばたき・視線を入力しました。6ケース・702点を取得し、開閉値の範囲は各比較で0〜約0.918、微笑みは最大約0.56でした。カメラやマイクを使った実際の顔・音声への追従は未確認です。[VTube Studio APIの実測CSV](vts-greeting-smile-check.csv)

Cubism Coreでも、左斜め・正面・右斜めで開眼と閉口、半目と半開口、閉眼と全開口を確認しました。閉眼では白目と虹彩が隠れています。比較動画の約1.22秒では、閉眼へ移る途中に虹彩の細い帯が両版で見えます。[9姿勢の確認画像](greeting-smile-eye-and-mouth-check.png)

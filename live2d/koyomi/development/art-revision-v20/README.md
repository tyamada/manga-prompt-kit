# 小坂こよみ Live2D 全身原画修正版 v20

小坂こよみのVTube Studio用全身モデルです。手振り、指差し、ガッツポーズ、手のひら返し、おじぎ、自己紹介、説明・お礼の通し、重心移動と6表情を収録しています。

## ダウンロード

- [VTube Studio用SDK 5.0配布ZIP](koyomi-art-revision-v20-vts-sdk50.zip)
- [ランタイムの入口（model3.json）](runtime/koyomi-art-revision-v20/koyomi-art-revision-v20.model3.json)
- [SHA-256照合値](SHA256SUMS)

ZIPを展開し、`koyomi-art-revision-v20` フォルダーをVTube Studioの `Live2DModels` に配置します。モデル一覧でこよみを選び、ホットキー設定から各モーション・表情を呼び出せます。

## 実機で確認した内容

[採用音声I付きの実機動画](preview/koyomi-v20-native-vts-voice-i.mp4)は、MacのSteam版VTube Studio 1.35.10で全8モーションを順番に再生したものです。映像とアプリ音声を同時に記録し、録画後の同期補正は行っていません。自己紹介と説明・お礼の通しでは、合計6区間で口の描画が音声の約2〜11 ms後でした。実カメラとマイクの追従は未検証です。

- [動画内の再生時刻と検証手順](verification/native-vts/README.md) · [実機の測定結果](verification/native-vts/results.json)
- [重心移動だけのv19・v20比較](preview/koyomi-weight-v19-v20.mp4) · [腰・ひざ・足元の拡大](preview/weight-closeup.jpg) · [重心移動の測定結果](verification/weight-verification.json)

重心移動では腰を画面左へ約15 px、右へ約16 px動かし、体重をかける側のひざを曲げます。足裏の輪郭は確認した11姿勢で一致し、約6.4秒で待機姿勢に戻ります。

## 利用条件

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部

独自のモデル・原画加工・テクスチャ・表情・モーション・文書・検証記録・動画の映像部分には、権利を有する範囲で **CC BY 4.0** を適用します。作者・出典・ライセンスを示し、改変した場合はその旨を明記してください。[ライセンスとクレジット](runtime/koyomi-art-revision-v20/LICENSE.md)

実機動画の音声は **VOICEVOX:春日部つむぎ（採用音声I）** です。合成音声は **CC BY 4.0の適用範囲外** で、音声の再利用には各公式規約が適用されます。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

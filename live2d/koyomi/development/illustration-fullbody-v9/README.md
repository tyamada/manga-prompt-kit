# 小坂こよみ 全身原画版 v9

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v9)から取得できます。実行前に[制作時の配置と依存関係](../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/BuildFresh.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v9/source/BuildFresh.java) · [source/assemble_runtime.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v9/source/assemble_runtime.py) · [source/extract_palm_cels.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v9/source/extract_palm_cels.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

開発版v8（`ce1a3c3be2dffbbeea9cdc668b0c0d91e93ae3d6`）を基に、説明で手のひらを返すときの指先の二重線を修正しました。二枚が同時に見えていた区間に途中形状を二枚描き足し、上を向いた手の線も整理しました。手は一枚ずつ表示し、腕の動きと袖口の位置、発話のカーブは引き継いでいます。

[編集用CMO3](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v9/koyomi-illustration-v9.cmo3) · [VTube Studio用 SDK 5.0 改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip) · [移行前のSHA-256](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip.sha256) · [ランタイム入口](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/runtime/koyomi-illustration-v9/koyomi-illustration-v9.model3.json) · [導入手順](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/runtime/koyomi-illustration-v9/INSTALL.md)

編集原本は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v9/README.md)に移行しました。Mac版Cubism Editor 5.3.05 FREE版でコピーを開いた際、全37メッシュの原画参照が自動復旧されました。FREE版の保存制限により、復旧後の保存と再読み込みは未検証です。原本のSHA-256は[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/SHA256SUMS)で確認できます。

新公開元の改訂版（migration-r1）は、旧ZIP内の `LICENSE.md` を更新したものです。モデルとモーションは同じです。照合には改訂版のSHA-256を使用してください。

## Mac版VTube Studioでの確認

[採用音声I付き実機録画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/preview/koyomi-v9-vts-native-voice-i.mp4) · [字幕](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/preview/koyomi-v9-vts-native-voice-i.vtt) · [実機の検証記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/verification/verification-v9-native.json)

| 確認箇所 | v9の録画 | 結果 |
| --- | --- | --- |
| 手のひらを返す途中 | 約13.13〜13.25秒 | v8の約13.0秒と姿勢を合わせて比較し、二重線が解消したことを確認 |
| 手のひらを戻す途中 | 約14.42〜14.54秒 | v8の約14.28秒と姿勢を合わせて比較し、二重線が解消し、手首と袖口がつながることを確認 |
| 指差し | 約23.30秒 | 伸ばした人差し指と握った指、袖口とのつながりを確認 |

[返す途中の連続8コマ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/preview/v8-v9-native-palm-turn.jpg) · [戻す途中の連続8コマ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/preview/v8-v9-native-palm-return.jpg) · [指差しの実機画像](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/preview/v9-native-point.jpg)

検証用コピーで採用音声Iを設定し、ウィンドウ映像とアプリ音声を同時収録しました。保存した動画は収録ファイルそのままです。収録音声は冒頭・途中・終盤で採用音声Iと照合しています。記録した口のタイミングはAPI値に基づくため、映像上の口の開閉との時間差は未確定です。カメラとマイクは使用していません。

## 手の大きさと描画

| 右手の形 | v8 | v9 |
| --- | --- | --- |
| 通常手 | 83 × 137 px | 83 × 137 px |
| 手振りの開いた手 | 85 × 139 px | 85 × 139 px |
| 指差し | 65 × 146 px | 65 × 146 px |
| 上を向いた手のひら | 60 × 108 px | 61 × 108 px |

手首の位置・向きをそろえ、Cubism Coreの描画から不透明度75%以上の幅と高さを原画ピクセルで計測しました。手振りの5形状と指差しはピクセル単位でv8と一致しました。上を向いた手のひらの幅は1px増えています。[形状と寸法の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/preview/v8-v9-hand-size-core.jpg) · [Cubism Coreの測定結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/verification/verification-v9-core.json)

`ParamRigPalmTurnR` の既定値は0です。説明と通し確認では、0、0.08、0.16、0.23、0.32、0.47、0.66、1をステップ補間で通ります。Cubism Coreで両モーションを1 ms間隔で評価した全時点で、手のパーツ一枚だけが有効でした。

## 素材と利用条件

手のひらの追加素材はv8の手の形を参考に作画し、袖口を基準に切り出しました。[元の追加作画](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/source/palm-cels-reference.png)と[切り出し手順](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v9/source/extract_palm_cels.py)を参照してください。元のモデル素材は[v3](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v3/source/layers)と[v6](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v6/source/layers)の順に重ね、v9の[追加パーツ](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/source/layers)を最後に重ねて使用します。追加パーツにはv8から引き継いだ手振りの中間形状3枚も含まれます。

独自のモデル・モーション・映像は権利を有する範囲で[CC BY 4.0](../../../koyomi-legacy.md#license)を適用します。録画の音声は **VOICEVOX:春日部つむぎ（採用音声I）** で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [春日部つむぎの利用規約](https://tsumugi-official.studio.site/rule)

## 音声付き紹介動画

[v9の紹介動画（19.4秒）](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.mp4) · [字幕](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.vtt) · [音声と描画の確認結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v9/verification/verification-introduction.json)

全身と上半身を並べ、手振り、手のひらを返して説明する動き、お礼のおじぎ、まばたきと重心移動を紹介します。公開済みのv9ランタイムをCubism Coreで描画し、v8の紹介動画と同じナレーション、字幕、発話のタイミングを使いました。

動画の映像部分は権利を有する範囲でCC BY 4.0を適用します。音声は **VOICEVOX:春日部つむぎ** で、CC BY 4.0の適用範囲外です。[利用条件](../../../koyomi-legacy.md#license)

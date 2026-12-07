# 三輪くるみ 全身原画版 v12（開発用）

試作版v11の待機動作で、姿勢を切り替えたときに左右の靴がわずかに動く点を修正しました。体は動作の全身原画v2と本人左への待機原画v3の作画を参照しています。待機の6姿勢に、中央の全身立ち絵から切り出した同じ両足の靴を使います。足首の重なる部分には、切り出し境界をなじませるための固定マスクを入れました。

- [全身プレビュー（無音）](preview/kurumi-v12-core-preview.mp4)
- [待機中の足元比較](verification/idle-shoes-comparison.png)
- [Cubism Editor用 CMO3](source/kurumi-illustration-v12.cmo3)
- [VTube Studio用 SDK 5.0 ZIP](kurumi-illustration-v12-sdk50.zip)
- [Cubism Core 確認記録](verification/core-check.json)
- [Mac版VTube Studio 実機確認](verification/vts-native-check.md)

## 音声付き紹介動画

- [YouTubeで見る](https://youtu.be/gjG-SFkI418) · [横長紹介動画（20.3秒）](preview/kurumi-v12-landscape-introduction.mp4) · [比較した台詞と制作シナリオ](voice/landscape-scenario.md)

- [紹介動画（縦型・18秒・日本語字幕付き）](preview/kurumi-v12-voiced-introduction.mp4)
- [字幕データ](preview/kurumi-v12-voiced-introduction.vtt) · [VOICEVOX編集用プロジェクト](voice/kurumi-v12-introduction.vvproj)

あいさつ、待機中の重心移動、ガッツポーズ、6種の表情を、頭から靴まで入る画角で紹介します。通常表示の発話は合成音声に合わせて口の動きを付け、動作・表情の場面では各全身原画の表情を使います。1080 × 1920 px、30 fps、H.264 / AACです。字幕と「こんにちは」「ガッツポーズ」の動きの対応、6区間の音声、全身の収まりを確認しました。

ナレーションは **VOICEVOX:四国めたん（ノーマル）**。合成音声の利用条件は[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[四国めたんの利用ガイドライン](https://zunko.jp/guideline.html)を参照してください。

## モデル設定

待機中は、腰や膝を描いた各姿勢の原画を順に切り替えます。靴メッシュはどの姿勢でも同じ座標と不透明度で表示します。ガッツポーズ、笑顔付きのあいさつ、6種の表情も収録しています。

Cubism Core 6.0.513 で、待機を30 fpsで確認しました。6姿勢間で靴メッシュの座標が一致し、靴の描画領域が416 × 880 pxの比較画像で画素単位に一致しました。ガッツポーズ・待機・あいさつから通常表示に戻ることと、6種の表情の表示も確認しました。MacのSteam版VTube Studio 1.35.10で、3モーション、6表情、表情解除を確認しました。初期倍率を0.31に調整し、配布設定で起動し直して頭から靴まで表示されることを確認しました。カメラ・マイクによる追従は未検証です。

ZIP内の `kurumi-illustration-v12` フォルダーをVTube Studioの `Live2DModels` に置き、`Guts Pose`、`Idle Weight Shift`、`Smiling Greeting` を必要なキーに割り当てます。表情は `Art Neutral`、`Art Smile`、`Art Laugh`、`Art Smug`、`Art Surprise`、`Art Worried` です。待機は1サイクル再生します。

原画の登録値と切り出しは [cel-registration.tsv](source/cel-registration.tsv) と [prepare_cels.py](source/prepare_cels.py) に収録しました。[build.sh](source/build.sh) は Cubism Editor 5.3、Java 21、PythonのPillow・NumPy・OpenCVと、試作版v9の編集用CMO3と補助コード、および制作時の全身原画を使用します。これらのビルド入力の一部は制作環境にあります。編集には、この版のCMO3をCubism Editorで開いてください。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。[利用条件とクレジット](runtime/kurumi-illustration-v12/LICENSE.md)

# 小坂こよみ Live2D 旧配布版の案内と制作記録

> **小坂こよみの公開先が変わりました。** [モデル紹介・動作比較](https://tyamada.github.io/koyomi-live2d/) · [新しいリポジトリ](https://github.com/tyamada/koyomi-live2d) · [通常版 v38](https://github.com/tyamada/koyomi-live2d/tree/main/runtime) · [開発版一覧](https://github.com/tyamada/koyomi-live2d/blob/main/development/README.md)
> 以下は移行前の資料です。旧版と比較動画は引き続き参照できます。

[旧版の利用条件](#license) · [クレジットと出典](#credits) · [移設前の公開資料](https://github.com/tyamada/manga-prompt-kit/tree/4cd9e5b923c6b30a191c07febb7ff30bf9df1097/live2d/koyomi)

[Live2D制作依頼の原文と画像生成指示（Qiita「マンガ制作」第12回の参照資料）](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/handoff-prompts.md)

**自己紹介 開発版v50（フェーズ2.5）** · [VTube Studio用の実行モデル（SDK 5.0）](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/runtime/koyomi-point-intro-v50) · [採用音声I付きの実機比較動画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-vts-comparison-voice-i.mp4) · [6.017秒以降の検証結果](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/README.md#6017秒以降の追加確認) · [実機のコマ送り画像](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/native-skirt-tail.jpg)

自己紹介の6.0秒付近でスカート脇に現れる袖の断片を修正しました。Mac版VTube Studioの録画202コマで、6.017秒以降から待機姿勢に戻るまで断片が再び現れないことを確認しました。比較動画のv50側では約17.31秒が修正箇所です。

モデル・素材・検証資料・動画の映像部分には、権利を有する範囲で [CC BY 4.0](#license) を適用します。動画の **VOICEVOX:春日部つむぎ（採用音声I）** の音声は適用範囲外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) が適用されます。

**指立てをほどく手の動き 開発版v23（フェーズ2.5）** · [VTube Studio用の実行モデル（SDK 5.0）](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/runtime/koyomi-point-intro-v23) · [採用音声I付きの実機比較動画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/koyomi-point-intro-v23-vts-comparison-voice-i.mp4) · [導入手順と検証結果](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/README.md)

自己紹介の4.50〜4.52秒で、指の内側の線を調整しました。v22とv23をMac版VTube Studioの同じ画角で比較できます。修正後の該当箇所は動画の約16秒です。

モデル・原画・動画の映像部分には、権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。**VOICEVOX:春日部つむぎ（採用音声I）** の音声は適用範囲外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) が適用されます。

**おじぎの影の濃さを調整した開発版（フェーズ2.5）** · [VTube Studio用の実行モデル（SDK 5.0）](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/runtime/koyomi-phase25-shadow-density) · [採用音声I付きの実機比較動画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/showcase-shadow-density/shadow-density-vts-comparison-voice-i.mp4) · [導入手順と検証結果](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/showcase-shadow-density/README.md)

「説明・お礼の通し」の胸元の影を採用原画に近づけました。動画の20.73秒から修正後、35.29秒付近が最も深いおじぎです。モデルと映像には権利を有する範囲でCC BY 4.0を適用し、音声の **VOICEVOX:春日部つむぎ（採用音声I）** は適用範囲外です。

**全身原画修正版 v24（開発版）** · [音声付き紹介動画（YouTube、15.7秒）](https://www.youtube.com/watch?v=9oYV-6olwFk) · [編集データ・VTube Studio用モデル・検証結果](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/art-revision-v24/README.md)

紹介動画の映像部分には、権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。**VOICEVOX:春日部つむぎ（採用音声I）** の合成音声は適用範囲外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) に従います。

**VTube Studio用 全身原画版 v9** · [モデル詳細](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v9/README.md) · [VTube Studio用 SDK 5.0 改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip) · [SHA-256](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip.sha256) · [音声付き紹介動画（19.4秒）](https://tyamada.github.io/manga-prompt-kit/#koyomi-v9-introduction) · [MP4](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.mp4) · [実機確認動画](https://tyamada.github.io/manga-prompt-kit/#koyomi-fullbody-v9-video)

[VTube Studio用 v3（左右の眉・胴体・呼吸）](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v3-tracking/README.md) · [比較動画と採用音声Iの通し再生](https://tyamada.github.io/manga-prompt-kit/#koyomi-v3-tracking)

[MacのVTube Studio用 SDK 5.0開発版v1](https://github.com/tyamada/koyomi-live2d/blob/1ad702bec5bb0f0c501e5c5ed90bf2443b82d40a/development/vts-sdk50-v1/README.md)に、導入用ZIP、割り当て表、採用音声Iの比較動画と追従確認の計測CSVをまとめています。[v2の短いまばたき修正版](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/development/vts-sdk50-v2-short-blink/README.md)では、130 msの閉眼を修正しています。

[制作・確認記録（v21〜v44）](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/guides/production.md)は新公開元に統合しました。[v68](https://github.com/tyamada/koyomi-live2d/blob/6733b6f9d1a6eba6efc6e7172e0a6e2ef504871f/development/v68-introduction-rig/README.md)・[v70](https://github.com/tyamada/koyomi-live2d/blob/8e822858c44e3ef0ec3df3982dd8584b2f9b7e86/development/v70-single-left-eyelid/README.md)・[VTS版v1](https://github.com/tyamada/koyomi-live2d/blob/1ad702bec5bb0f0c501e5c5ed90bf2443b82d40a/development/vts-sdk50-v1/README.md)・[VTS版v2](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v2-short-blink/README.md)の移行資料は、[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/8e822858c44e3ef0ec3df3982dd8584b2f9b7e86/SHA256SUMS)で確認できます。

## 移行した開発版の入手先

各版の制作記録と導入手順を新公開元にまとめました。改訂版ZIPでは同梱の利用条件の参照先を更新しました。モデルとモーションは旧ZIPと同じです。各版のREADMEにある改訂版のSHA-256で照合してください。

| 制作記録 | 配布ファイル |
|---|---|
| [3Dボーンv2 r13](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r13/README.md) | [改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip) |
| [3Dボーンv2 r22](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/3d-bone-v2-r22/README.md) | [改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22-migration-r1.zip) |
| [r22 紹介動画と検証記録](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r22/introduction/README.md) | [全身紹介](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r22/introduction/koyomi-3d-bone-v2-r22-introduction.mp4) · [構造比較](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/3d-bone-v2-r22/introduction/koyomi-3d-bone-v2-r22-structure.mp4) |
| [VTS版 v27](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) | [改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip) |
| [VTS版 v3](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v3-tracking/README.md) | [改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v3-tracking/koyomi-vts-v3-sdk50-migration-r1.zip) |
| [VTS版 v5](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v5-full-body-gestures/README.md) | [改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip) |

### 関連する制作資料

- [全身原画修正版 v24](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/art-revision-v24/README.md)
- [v24 紹介動画の再生成](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/art-revision-v24/introduction/README.md)
- [全身原画版 v3](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v3/README.md)
- [全身原画版 v6](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v6/README.md)
- [全身原画版 v9](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v9/README.md)
- [表情の中間原画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/expression-bridge-middle-refined/README.md)
- [手のひら返し v5](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/palm-return-v5/README.md)
- [自己紹介 v23](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/README.md)
- [自己紹介 v50](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/README.md)
- [おじぎの影](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/showcase-shadow-density/README.md)

r22の2本は公開時のMP4と同一です。音声は **VOICEVOX:春日部つむぎ**（採用音声I）で、CC BY 4.0の対象外です。[音声の出典と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/VOICE.md)を参照してください。

### 開発版の比較動画6本

新公開元で[比較動画の一覧と検証記録](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/README.md#開発版の比較動画)を確認できます。旧版と同じMP4を収録しています。

- [r21・r22の手の低速比較（無音）](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/3d-bone-v2-r22/r22-comparison.mp4)
- 採用音声I付き　[表情の中間原画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/expression-bridge-middle-refined/verification/koyomi-surprise-idea-middle-retake-vts-comparison.mp4) · [手のひら返し v5](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/palm-return-v5/koyomi-palm-return-v5-vts-comparison-voice-i.mp4) · [自己紹介 v23](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/koyomi-point-intro-v23-vts-comparison-voice-i.mp4) · [自己紹介 v50](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-vts-comparison-voice-i.mp4) · [おじぎの影](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/showcase-shadow-density/shadow-density-vts-comparison-voice-i.mp4)

### 版別の利用条件と原画資料

各版の利用条件は新公開元で確認できます。動画に含まれる合成音声 **VOICEVOX:春日部つむぎ** は CC BY 4.0 の対象外です。[音声の出典と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/VOICE.md)もご確認ください。

| 系列 | 利用条件 |
|---|---|
| 3Dボーンv2 | [r13](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13/LICENSE.md) · [r22](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22/LICENSE.md) |
| 全身原画版 | [v3](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/illustration-fullbody-v3/runtime/koyomi-illustration-v3/LICENSE.md) · [v6](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/illustration-fullbody-v6/runtime/koyomi-illustration-v6/LICENSE.md) · [v9](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/illustration-fullbody-v9/runtime/koyomi-illustration-v9/LICENSE.md) |
| 全身原画修正版 | [v24](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/art-revision-v24/runtime/koyomi-art-revision-v24/LICENSE.md) |
| フェーズ2.5 | [表情の中間原画](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/phase-2-5/expression-bridge-middle-refined/runtime/koyomi-phase-2-5-expression-bridge-middle-refined/LICENSE.md) · [手のひら返し v5](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/phase-2-5/palm-return-v5/runtime/koyomi-animated-refs-v5/LICENSE.md) · [自己紹介 v23](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/phase-2-5/point-intro-v23/runtime/koyomi-point-intro-v23/LICENSE.md) · [自己紹介 v50](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/phase-2-5/point-intro-v50/runtime/koyomi-point-intro-v50/LICENSE.md) · [おじぎの影](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/phase-2-5/showcase-shadow-density/runtime/koyomi-phase25-shadow-density/LICENSE.md) |
| VTube Studio版 | [v2](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/vts-sdk50-v2-short-blink/LICENSE.md) · [v3](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/vts-sdk50-v3-tracking/koyomi-vts-v3/LICENSE.md) · [v5](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures/LICENSE.md) · [v27](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity/LICENSE.md) |

原画資料は、[両腕を開いたときの上袖の作画資料](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/full-body-hands/arms-open-upper-sleeve-reference/README.md)と[全身原画版v5のポーズ資料](https://github.com/tyamada/koyomi-live2d/blob/03b7e5dbf4df203b02d0e0448f9301f8beccea72/development/illustration-fullbody-v5/intent-pose-sheets/README.md)を参照してください。

## 通常配布版 v38

『ためし部』小坂こよみの**採用音声Iを反映したv38**です。確認済みv36の顔立ち・左右上下の顔向き・傾き・まばたき・口・6表情・髪揺れを保持しています。右80度の独立試作v37は統合していません。

![6表情](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/preview/six-expressions.jpg)

[採用音声I付き30秒](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-30s.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-30s-silent.mp4) · [左斜め・音声付き](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-l45-30s.mp4) · [左斜め・無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-l45-30s-silent.mp4)

音声：**VOICEVOX:春日部つむぎ**。最初の約9秒が自己紹介、後半が6表情です。動画と音声を別々にずらす同期補正や収録後の音声差し替えはありません。待ち時間は映像と音声を一緒にカットしました。

[モデル・PSD・CMO3・確認動画の配布ZIP](https://github.com/tyamada/manga-prompt-kit/releases/tag/koyomi-live2d-v38-20261125)

#### 過去の自己紹介と部位別の確認動画

[自己紹介（9.5秒・音声付き）](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/self-introduction.mp4) · [無音版](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/self-introduction-silent.mp4)

部位別の確認動画はすべて無音です。

- 顔と表情　[顔向き](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/head-turn-check.mp4) · [視線](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/gaze-check.mp4) · [眉](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/brow-check.mp4) · [眉の角度](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/brow-angle-check.mp4) · [口](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/mouth-check.mp4) · [表情](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/expression-test.mp4)
- 髪と物理演算　[髪の動き](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/hair-test.mp4) · [毛束](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/hair-strands-check.mp4) · [物理演算あり](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/physics-on.mp4) · [物理演算なし](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/physics-off.mp4)

確認動画は新公開元の固定版に移行しました。[音声の出典と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/VOICE.md)と[動画の照合値](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/SHA256SUMS)も参照できます。

### 再生・編集

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/runtime)をフォルダー構成を保ったまま取得し、`koyomi.model3.json` を開いてください。

1. Cubism Viewer（SDK5.3対応）で [runtime/koyomi.model3.json](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/runtime/koyomi.model3.json) を開きます。配布モデルは無音です。
2. 自動目パチ・カーソル追従・呼吸・アイドリング・手動表情を解除し、パラメータを初期値へ戻します。髪の物理演算をオンにして `ShowcaseBoth`（左右連続）または `ShowcaseL45`（左斜め）を再生します。
3. 手動表情は6種類。`HairStrandsCheck`の直接駆動検査では物理演算をオフにします。
4. 編集原本は新公開元の [CMO3](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v38.cmo3)、原画は新公開元の [39層PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v38.psd)。新公開元の[層一覧と編集原本の復元先](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/source/layers.json)も参照してください。分割素材を再編集する場合は、新公開元の[原画パーツ](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/parts)、[毛束](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/strands)、[鼻筋と耳の補完素材](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/source)から必要なPNG・SVGを取得し、作業用コピーの `source/` 以下に同じ階層で配置してください。
5. 自分の環境で音声を加える場合は [採用Iの調声JSONと手順](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を使用してください。単体WAVは同梱しません。

### 確認した範囲

![まばたきと口](https://raw.githubusercontent.com/tyamada/koyomi-live2d/08ce42fbf63c363aab1ab7360b94e6803e68e904/preview/blink-mouth-check.jpg)

口と音声の測定差は左右連続・左斜めとも約0.012秒（30fpsの1フレーム約0.033秒以内）。肩4領域の移動0px。採用Iの録音との相関は0.997／0.994。[連続シーン検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/verification/both-video-verification.json)・[左斜め検査](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/verification/l45-video-verification.json)。

採用Iは元の音声と音素長・間・総サンプル数が同一で、既存の動作曲線を維持しました。アトラス配置済みの確認済み編集原本から再出力し、MOC3・PNG・物理JSONの完全一致も確認しています。[編集原本の再出力](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/verification/editor-roundtrip.json)・[採用と保持の記録](https://github.com/tyamada/koyomi-live2d/blob/79a12364f3b2d14fdf6253e7085890a4f116deb3/verification/v38-adoption.json)。測定には録画フレーム間隔などの限界があります。

[v24の紹介動画の再生成手順](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/art-revision-v24/introduction/README.md#制作環境で紹介動画を再生成する)に、旧公開元の固定版から描画スクリプトを取得する方法と、採用記録・音声の照合方法をまとめています。再生成には別途、制作時の `art-revision-v1/source/check_core.py`、採用音声Iの単体WAV、Cubism Coreなどが必要です。

45度は作画上の目安で、物理角度の計測値ではありません。80度への移行と同角度での自然な開閉・6表情、全身・手・VTube Studio追従は残作業です。旧版はリポジトリ履歴と過去Releasesに保持しています。

### 利用条件

独自モデル・編集素材・画像・モーション・調声設定・文書・動画の映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は例外**で、音声付き動画全体をCC BY 4.0のみで再利用できると解釈しないでください。[利用条件](#license)・[クレジット](#credits)。無音版も新公開元に収録。単体WAV・個人パスが映る全画面録画・SDKやアプリ本体は含みません。


### 右80度の開発版 v39

[右80度のまばたき・口の途中形状を改善した開発版](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v39-right80-continuous/README.md)を保存しました。採用音声Iと既存6表情を保持していますが、45度→80度の接続中に二重輪郭が残るため、通常配布のv38は維持します。確認動画・編集原本・実行モデルと未解決フレームはリンク先から取得できます。単体WAV・全画面録画は含みません。


### v40：右80度への表示切り替え

[v40の実行モデル・編集原本・確認動画](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v40-right80-switching/README.md)を追加しました。v38の顔立ち・採用音声I・既存6表情とv39の開閉を保持し、閉眼中に表示する側を切り替えて二重輪郭を解消した確認モーションです。全角度の連続モーフではありません。通常配布のv38と過去のReleasesは維持します。


### v42：固定中間向きの開閉試作

[v42のモデル・編集原本・確認動画](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v42-mid60-rig/README.md)を追加しました。v41の原画候補を17パーツへ分割し、約60度でのまばたき・口開閉と採用音声Iの同期をViewerで確認しています。45〜80度の連続モーフと既存6表情・髪揺れへの統合は未完了です。通常配布はv38を維持します。


### v43：顔立ちを保つ連続変形の検証試作

[v43の編集原本・実行モデル・採用音声I付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/development/v43-face-turn-study/README.md)を保存しました。v38の顔と開閉・6表情の階層を使い、同じパーツの連続変形を検証しています。**右80度の輪郭は未合格、v42のリグは未統合です。** 通常配布とReleasesはv38を維持します。


### v44：奥側の目と肌の下塗りの修正試作

[v44の編集原本・実行モデル・採用音声I付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v44-eye-skin-study/README.md)を保存しました。奥側の目と肌画像の表示切り替えを修正し、v38の通常〜45度の形と既存の開閉・6表情を保持しています。**右80度とv42リグの統合は未完成です。** 通常配布とReleasesはv38を維持します。


[v45の鼻先側の輪郭調整](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v45-nose-contour-study/README.md)に、Viewer確認動画と検証結果を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v45.cmo3` に復元してください。右80度の完成とv42の統合は引き続き制作中です。


[v46の横髪と頬の重なり調整](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v46-side-hair-study/README.md)にViewer確認動画を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v46.cmo3` に復元してください。右80度とv42の統合は制作中です。


[v47の中間輪郭と顎の調整](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v47-intermediate-contour-study/README.md)に無音のViewer確認動画を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v47.cmo3` に復元してください。v42リグの移植と右80度の仕上げは制作中です。


[v47の採用音声I付き確認動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v47-intermediate-contour-study/preview/study-turn-speaker-30s.mp4)を追加しました。Viewerでの内蔵出力による再録画です。


[v48のv42中間リグの移植](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v48-v42-rig-transfer-study/README.md)に採用音声I付きのViewer確認動画を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v48.cmo3` に復元してください。v42のリグを移植し、中間位置で開閉を確認しました。連続変形・中間側の6表情・右80度の仕上げは制作中です。


[v49の中間リグの眉調整](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v49-mid-rig-expression-study/README.md)に採用音声I付きのViewer確認動画を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v49.cmo3` に復元してください。v42側の手前の眉を既存の表情に連動させました。連続変形・襟元・右80度の仕上げは制作中です。


[v50の中間向きの襟元調整](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/development/v50-collar-clip-study/README.md)に採用音声I付きのViewer確認動画と編集データを収録しました。v42側の襟元に透過マスクを追加しました。二重輪郭・襟端・右80度の仕上げは制作中です。


[v53の中間向きの奥目調整](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v53-far-eye-study/README.md)に、実行用モデル、採用音声I付き確認動画と6表情の比較を収録しました。CMO3編集原本はリンク先にある旧公開元の固定版から取得し、SHA-256を照合してから `source/koyomi-v53.cmo3` に復元してください。

### 旧版のCMO3編集原本の保管と復元

v31・v45〜v49・v53・v66・v67の編集原本9件は非公開で保管しています。過去に公開したファイルは旧リポジトリの履歴に残っています。新公開元の各版の案内には、旧公開元の固定リンク、SHA-256、復元先を記載しています。[v66の復元手順](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v66-profile-runtime/README.md#cmo3編集原本の復元)・[v67の復元手順](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v67-breathing/README.md#cmo3編集原本の復元)を参照してください。

### v68とVTube Studio版v1の制作・確認記録

v68の編集原本は新公開元に収録しました。VTS版v1の編集原本は非公開で保管しています。VTube Studioでの利用には、下表の導入手順にある設定付きZIPを使用してください。

| 版と新公開元の手順 | 編集原本の保管場所 |
|---|---|
| [v68の復元・起動と10件の照合](https://github.com/tyamada/koyomi-live2d/blob/6733b6f9d1a6eba6efc6e7172e0a6e2ef504871f/development/v68-introduction-rig/README.md) | [`koyomi-v68.cmo3`](https://github.com/tyamada/koyomi-live2d/blob/6733b6f9d1a6eba6efc6e7172e0a6e2ef504871f/development/v68-introduction-rig/koyomi-v68.cmo3) |
| [VTS版v1の導入と13件の照合](https://github.com/tyamada/koyomi-live2d/blob/1ad702bec5bb0f0c501e5c5ed90bf2443b82d40a/development/vts-sdk50-v1/README.md) | 非公開。制作の基になった[通常版v38の編集原本](https://github.com/tyamada/koyomi-live2d/blob/6733b6f9d1a6eba6efc6e7172e0a6e2ef504871f/README.md#通常版-v38-の編集原本を復元する)は新公開元で取得できます。 |

#### v68　紹介用の表情と体の傾き

[編集原本の復元手順と検証範囲](https://github.com/tyamada/koyomi-live2d/blob/6733b6f9d1a6eba6efc6e7172e0a6e2ef504871f/development/v68-introduction-rig/README.md#cmo3編集原本の復元)に、外部PSDの対応と読み込み時の自動復旧を記載しています。FREE版の制限により、保存後の再読み込みとMOC3の再出力は未検証です。

[v67](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/development/v67-breathing/README.md)（`fc06d69`）を基に、右の笑い目を独立して操作できるようにし、浅い笑顔では開口を少し狭めました。体の傾きは肩と胸元を中心に反映し、頭と首の上端を固定しました。

- **制作時の確認**　Cubism Coreで顔の向き、目や口の動き、呼吸などを組み合わせて360通りを確認しました。体を傾けたときの頭部の頂点移動は0ピクセルでした。実行用6件を復元後、Cubism Viewer 5.3.05で呼吸の再生を確認しました。v67との12秒の比較試写では、同じ音声から求めた開口値を両版に適用しています。
- **制限と未検証範囲**　閉眼直前に左目の開閉線と笑い目の線が重なる場合があります。配信アプリでの再生、体の傾きが推奨範囲（−2.5〜+2.5）を外れる組み合わせ、大きく横を向いたときの専用の目への右笑い目の追加は未検証です。[制作時の詳細](https://github.com/tyamada/manga-prompt-kit/blob/c686cb983281b3f36c4fdd05476c9d69db45899a/live2d/koyomi/development/v68-introduction-rig/README.md)

#### VTS版v1　SDK 5.0向けの書き出しと追従確認

制作時のmain（`f7889fe`）と履歴を確認し、顔向き・まばたき・口パク・6表情・髪揺れと採用音声Iをまとめて検証した通常配布版v38（`5577dae`）を基にしました。Cubism Editor 5.3.05でSDK 5.0／Cubism 5.0対応を選んで書き出し、Cubism Coreの864通りの比較で頂点と不透明度がv38と一致しました。

- **設定**　MacのSteam版VTube Studio 1.35.10で表示を確認し、Auto-Setupの11項目を設定付き版では10項目に整理しました。表情04〜06は視線指定を外し、表情中も視線入力を優先します。通常版と設定付き版は別フォルダーに展開してください。
- **実機確認**　公式APIから検証入力を送り、67条件で1,026サンプルを記録しました。各条件の末尾4点の中央値で定常状態を判定しました。正面と左右8度で6表情を試した計18条件で、閉眼・視線・開口への応答を確認しました。自己紹介はボタンで再生でき、終了後に開口が0に戻りました。
- **未検証範囲**　この時点では実際の顔・声への追従と、VTube Studio内での採用音声Iとの同期は未計測でした。[後日の固定画角での試験記録](https://github.com/tyamada/koyomi-live2d/blob/bf58983c62ee2c39a27735335e292dc88b8f7777/development/vts-sdk50-v1/verification/vts-window-qa.md)も参照してください。[制作時の詳細](https://github.com/tyamada/manga-prompt-kit/blob/c686cb983281b3f36c4fdd05476c9d69db45899a/live2d/koyomi/development/vts-sdk50-v1/README.md)

両版の独自素材と比較動画の映像は、権利を保有する範囲で[CC BY 4.0](#license)を適用します。比較動画の採用音声I（**VOICEVOX:春日部つむぎ**、ノーマル）はCC BY 4.0の対象外です。[音声の出典と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/VOICE.md)

<a id="editor-v69-v72"></a>

### v69〜v72の編集原本

以下の編集原本は新公開元から取得できます。各版のフォルダーにあるREADMEと同じ場所にCMO3を保存し、[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/SHA256SUMS)でSHA-256を確認してください。

[v69](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v69-smile-blink/koyomi-v69.cmo3) · [v70](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v70-single-left-eyelid/koyomi-v70.cmo3) · [v71](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v71-left-eyelid-curve/koyomi-v71.cmo3) · [v72](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v72-half-open-smile/koyomi-v72.cmo3)

外部PSDの未確認範囲と配布用テクスチャとの色差は、各版の検証記録（[v69](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v69-smile-blink/README.md)・[v70](https://github.com/tyamada/koyomi-live2d/blob/8e822858c44e3ef0ec3df3982dd8584b2f9b7e86/development/v70-single-left-eyelid/README.md)・[v71](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v71-left-eyelid-curve/README.md)・[v72](https://github.com/tyamada/koyomi-live2d/blob/1e71f43977f1b7bd12831165b8f1e2bd241b2590/development/v72-half-open-smile/README.md)）を参照してください。

各版のPSD参照13件を番号付きの相対パスに変更し、個人パスと一時フォルダーの記録を除きました。各版の埋め込みPNG 638枚は変更前と同一です。外部PSD一式は同梱していません。原本を複製してから開いてください。

**2026年12月30日の確認**　Mac版 Cubism Editor 5.3.05 FREEで、修正前、修正版、修正版を閉じて開き直した後の初期表示を比較しました。キャンバスの同じ領域（1650 × 1210画素）で差は0画素でした。原画参照の自動復旧は修正前後とも0件でした。全モーションや外部PSDの再インポートは試していません。

**保存と再出力**　ワープデフォーマの変換の分割数が9×9の上限を超えるため、FREE版が保存とMOC3書き出しをキャンセルしました。Editorで保存したファイルの再読み込みと再出力結果の照合は未検証です。モデルの構造は維持しています。

### 統合原画と制作記録の取得

旧版の統合PSDは新公開元の[v25](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v25.psd)・[v26](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v26.psd)・[v27](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v27.psd)から取得できます。[毛束の照合結果](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/strands-check.json)、[左向きの原画記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/left-overlap-source.json)、[v36の設定記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/rig-notes-v36.json)も参照できます。v38の39層PSDを含め、元の配置に戻す場合は作業用コピーの `source/` に同じファイル名で保存してください。

編集原本 [v27](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/source/koyomi-v27.cmo3)・[v28](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/source/koyomi-v28.cmo3)・[v29](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/source/koyomi-v29.cmo3)・[v30](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/source/koyomi-v30.cmo3) は新公開元から取得し、作業用コピーの `source/` に元のファイル名で保存してください。[版別の制作記録と照合値](https://github.com/tyamada/koyomi-live2d/blob/873fec964f6649a83d6ac357025384ccaa1ae4f9/README.md)で確認できます。v29の記録名 `koyomi-v29-mouth.cmo3` は配布名 `koyomi-v29.cmo3` と同じ内容です。この4版について、原画の再インポート後の保存・再読み込みは未検証です。

v31の[35層の統合PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v31.psd)は、新公開元から取得し、[v31の復元手順](https://github.com/tyamada/koyomi-live2d/blob/d84c3052d2065de5eeb15ab4676124ef9707b5f1/README.md)に従って取得した編集原本と同じ `source/` フォルダーに `koyomi-v31.psd` として保存してください。このPSDは原画の比較用です。編集原本では首・肌、毛束、笑顔の目を別々に管理しているため、35層を一括で差し替えることはできません。

#### 差し替え用の原画

下表のCMO3とPSDを新公開元から取得し、作業用コピーの同じ `source/` フォルダーに保存してください。[版別の再インポート・保存・再読み込みの結果](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/README.md#旧編集原本にpsdを再インポートする)も参照してください。Cubism Editorで対応するCMO3を開き、再インポート時に表の原画名を選びます。アートメッシュを追加すると描画が重複することがあります。

| 取得先と復元先 | 編集原本（新公開元） | 差し替える原画名 |
|---|---|---|
| [`source/hair-strands-add.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/hair-strands-add.psd) | [`koyomi-v26.cmo3`](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v26.cmo3) | `hair-strands-add.psd` |
| [`source/happy-eyes.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/happy-eyes.psd) | [`koyomi-v25.cmo3`](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v25.cmo3) | `happy-eyes.psd` |
| [`source/koyomi-v17.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v17.psd) | [`koyomi-v21.cmo3`](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v21.cmo3) | `こよみ_元絵境界分割_v17.psd` |
| [`source/left-overlap-add.psd`](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/left-overlap-add.psd) | [`koyomi-v38.cmo3`](https://github.com/tyamada/koyomi-live2d/blob/548f99212fa9c3fa79290d3ba61c3a7e579da3f5/source/koyomi-v38.cmo3) | `left-overlap-add.psd` |

<a id="license"></a>

## Creative Commons Attribution 4.0 International

SPDX-License-Identifier: CC-BY-4.0

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部

このフォルダーの独自のモデル、編集素材、画像、モーション、セリフ、調声設定、文書、検証記録および動画の映像部分を、権利の存在と保有の範囲で **CC BY 4.0** により提供します。商用利用、改変、再配布ができます。作者・出典・ライセンスへのリンクを示し、改変した場合はその旨を明示してください。追加の用途制限・再配布禁止は設けません。

- [ライセンスの説明](https://creativecommons.org/licenses/by/4.0/deed.ja)
- [正式なリーガルコード](https://creativecommons.org/licenses/by/4.0/legalcode.ja)

AI生成・補完部分を含みます。著作権が成立しない部分について、排他的な権利を主張するものではありません。第三者の商標、ソフトウェア、音声ライブラリ等の権利を許諾するものではありません。

### 例外：合成音声

以下の動画に含まれる**音声はCC BY 4.0の対象外**です。

- [全身原画修正版v24の紹介動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/art-revision-v24/introduction/koyomi-v24-introduction-voice-i.mp4)（採用音声I）
- [表情の中間原画](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/expression-bridge-middle-refined/verification/koyomi-surprise-idea-middle-retake-vts-comparison.mp4)（採用音声I）
- [手のひら返し v5](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/palm-return-v5/koyomi-palm-return-v5-vts-comparison-voice-i.mp4)（採用音声I）
- [おじぎの影](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/showcase-shadow-density/shadow-density-vts-comparison-voice-i.mp4)（採用音声I）。GitHub Pages掲載版 `docs/media/koyomi-shadow-density-vts-comparison.mp4` にも同じ利用条件が適用されます。
- [自己紹介 v23](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/koyomi-point-intro-v23-vts-comparison-voice-i.mp4)（採用音声I）。[開発版の確認結果と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v23/README.md)。GitHub Pages掲載版 `docs/media/koyomi-point-intro-v23-vts-comparison-voice-i.mp4` にも同じ利用条件が適用されます。
- [自己紹介 v50](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-vts-comparison-voice-i.mp4)（採用音声I、VOICEVOX:春日部つむぎ）。[開発版の確認結果と利用条件](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/development/phase-2-5/point-intro-v50/README.md)。 GitHub Pages掲載版 `docs/media/koyomi-point-intro-v50-vts-comparison-voice-i.mp4` にも同じ利用条件が適用されます。
- [`preview/showcase-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-30s.mp4)
- [`preview/showcase-l45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/showcase-l45-30s.mp4)
- [`preview/self-introduction.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/self-introduction.mp4)
- [`development/v23-expression-study/preview/showcase-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v23-expression-study/preview/showcase-30s.mp4)
- [`development/v32-profile-rig/preview/showcase-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v32-profile-rig/preview/showcase-30s.mp4)
- [`development/v32-profile-rig/preview/showcase-r45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v32-profile-rig/preview/showcase-r45-30s.mp4)
- [`development/v33-smooth-turn/preview/showcase-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-turn-30s.mp4)
- [`development/v33-smooth-turn/preview/showcase-r45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v33-smooth-turn/preview/showcase-r45-30s.mp4)
- [`development/v34-depth-study/preview/showcase-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-turn-30s.mp4)
- [`development/v34-depth-study/preview/showcase-r45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v34-depth-study/preview/showcase-r45-30s.mp4)
- [`development/v35-left-turn-study/preview/showcase-both-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-both-30s.mp4)
- [`development/v35-left-turn-study/preview/showcase-l45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v35-left-turn-study/preview/showcase-l45-30s.mp4)
- [`development/v36-left-depth-study/preview/showcase-both-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-both-30s.mp4)
- [`development/v36-left-depth-study/preview/showcase-l45-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v36-left-depth-study/preview/showcase-l45-30s.mp4)

音声にはVOICEVOXおよび春日部つむぎの規約が適用されます。音声を含めた動画全体をCC BY 4.0のみで再利用できると解釈しないでください。映像部分と各フォルダーの無音版は上記のCC BY 4.0で利用できます。音声単体のWAVは配布していません。

[第三者クレジットと規約](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/guides/credits.md)と[旧版のクレジットと利用条件](#旧版のクレジットと利用条件)および[v32横顔試作の個別クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v32-profile-rig/CREDITS.md)、[v33のクレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/CREDITS.md)、[v34のクレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/CREDITS.md)、[v35のクレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/CREDITS.md)、[v36のクレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/CREDITS.md)も確認してください。

### クレジット例

```text
『ためし部』小坂こよみ Live2Dモデル v38
© こまいろ日和／校内くらし試作部
出典：https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/koyomi
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
改変：顔向きモーションを変更（改変した場合の記載例）
```


v38の現在の音声付き動画2本は採用音声Iです。個別の適用範囲は現在版の[CREDITS.md](#credits)も参照してください。過去の動画の音声例外も引き続き維持します。


v39開発版の [`development/v39-right80-continuous/preview/right80-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-voice-30s.mp4) と [`development/v39-right80-continuous/preview/right80-turn-refined-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v39-right80-continuous/preview/right80-turn-refined-30s.mp4) も、合成音声はCC BY 4.0対象外です。[開発版の利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v39-right80-continuous/LICENSE.md)。過去の音声例外は維持します。


v40の [`development/v40-right80-switching/preview/right80-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-turn-30s.mp4) と [`development/v40-right80-switching/preview/right80-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v40-right80-switching/preview/right80-voice-30s.mp4) の合成音声もCC BY 4.0対象外です。[v40の利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/LICENSE.md)と[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v40-right80-switching/CREDITS.md)を確認してください。既存版の音声例外も維持します。


v42の [`development/v42-mid60-rig/preview/mid60-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v42-mid60-rig/preview/mid60-voice-30s.mp4) の合成音声もCC BY 4.0対象外です。[v42の利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/LICENSE.md)と[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v42-mid60-rig/CREDITS.md)を確認してください。既存版の音声例外を維持します。


v43の [`development/v43-face-turn-study/preview/study-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-turn-30s.mp4) と [`development/v43-face-turn-study/preview/study-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v43-face-turn-study/preview/study-voice-30s.mp4) の合成音声もCC BY 4.0対象外です。[v43の利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/LICENSE.md)と[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v43-face-turn-study/CREDITS.md)を確認してください。既存版の音声例外を維持します。


v44の [`development/v44-eye-skin-study/preview/study-turn-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-turn-30s.mp4) と [`development/v44-eye-skin-study/preview/study-voice-30s.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v44-eye-skin-study/preview/study-voice-30s.mp4) の合成音声もCC BY 4.0対象外です。[v44利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/LICENSE.md)と[クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v44-eye-skin-study/CREDITS.md)を参照してください。独自の肌下塗り素材は権利の存在・保有の範囲でCC BY 4.0とし、既存の音声例外を維持します。


v45の確認動画の合成音声にも、[v45利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v45-nose-contour-study/LICENSE.md)に記載の音声例外を適用します。


v46の確認動画の合成音声にも、[v46利用条件](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v46-side-hair-study/LICENSE.md)に記載の音声例外を適用します。


v47と組み合わせる採用音声Iには[音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v47-intermediate-contour-study/LICENSE.md)を適用します。


v48と組み合わせる採用音声Iには[音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v48-v42-rig-transfer-study/LICENSE.md)を適用します。


v49と組み合わせる採用音声Iには[音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v49-mid-rig-expression-study/LICENSE.md)を適用します。


v50と組み合わせる採用音声Iには[音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v50-collar-clip-study/LICENSE.md)を適用します。


v53の独自素材と動画の映像部分には[個別の利用条件](https://github.com/tyamada/koyomi-live2d/blob/d3608bd1f453d9197b8a44edb63130842e20f374/development/v53-far-eye-study/LICENSE.md)が適用されます。v53の確認動画に含まれる合成音声はCC BY 4.0の対象外です。

v69の [比較試写](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v69-smile-blink/preview/koyomi-v68-v69-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v70の [比較試写](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v70-single-left-eyelid/preview/koyomi-v69-v70-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v70の [同期修正後のViewer実録画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v70-single-left-eyelid/preview/viewer-v70-synchronized.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v71の [Viewer比較動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v71-left-eyelid-curve/preview/koyomi-v70-v71-viewer-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v72の [半目とまばたきの比較動画](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/development/v72-half-open-smile/preview/koyomi-v71-v72-smile-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

全身原画版v3の [VTube Studio実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v3/preview/koyomi-illustration-v3-native-voice-i.mp4) に含まれる **VOICEVOX:春日部つむぎ（採用音声I）** の合成音声もCC BY 4.0の対象外です。[v3の利用条件とクレジット](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v3/README.md#mac版vtube-studioの実機録画)を確認してください。
全身原画版v6の [VTube Studio実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v6/preview/koyomi-illustration-v6-native-voice-i.mp4) に含まれる **VOICEVOX:春日部つむぎ（採用音声I）** の合成音声もCC BY 4.0の対象外です。

全身原画版v9の [VTube Studio実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/preview/koyomi-v9-vts-native-voice-i.mp4) に含まれる **VOICEVOX:春日部つむぎ（採用音声I）** の合成音声もCC BY 4.0の対象外です。

全身原画版v9の [音声付き紹介動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v68の [比較試写](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/preview/koyomi-v67-v68-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

v70の [Viewer実録画](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v70-single-left-eyelid/preview/viewer-v70-audio-check.mp4) に含まれる **VOICEVOX:春日部つむぎ** の合成音声もCC BY 4.0の対象外です。

VTube Studio用開発版v1の [比較動画](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v1/preview/koyomi-v38-vts-comparison.mp4) に含まれる **VOICEVOX:春日部つむぎ**（採用音声I）の合成音声もCC BY 4.0の対象外です。

<a id="credits"></a>

## クレジット

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- 制作・書き出し・実行確認：Live2D Cubism Editor / Viewer 5.3.05
- v38は再出力確認済みv36のモデル・原画・動作を保持し、ユーザー採用の修正版I音声を反映しました。新規画像生成はありません。基礎素材には過去のAI生成・補完部分を含みます。

独自素材は[CC BY 4.0](#license)、合成音声は例外です。VOICEVOXと春日部つむぎの規約を別途確認してください。

- [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)
- [VOICEVOX Q&A](https://voicevox.hiroshiba.jp/qa/)
- [春日部つむぎ公式規約案内](https://tsumugi-official.studio.site/rule)

音声を含む場合のクレジット例：`音声：VOICEVOX:春日部つむぎ`。音声を素材として取り出して配布する許可を、本ライセンスで与えるものではありません。独自映像の再利用には無音版も利用できます。

Live2DのSDK・Core・Editor・Viewerおよび改変Viewerの実行ファイルは含みません。各ソフトウェアや商標にCC BY 4.0を適用するものではありません。こよみの外見は春日部つむぎの公式キャラクター画像ではありません。

- [Cubism Editor使用許諾契約](https://www.live2d.com/eula/live2D-editor-software-license-agreement_jp.html)
- [Cubism Core使用許諾契約](https://www.live2d.com/eula/live2d-proprietary-software-license-agreement_jp.html)

### 旧版のクレジットと利用条件

- キャラクター・作品：『ためし部』小坂こよみ／こまいろ日和（Komairo Hiyori）
- 音声：**VOICEVOX:春日部つむぎ**
- モデル制作・書き出し：Live2D Cubism Editor 5.3.04
- 分割素材にはAIによる隠れた部分の補完を含みます。見えている輪郭・髪・耳・鼻は元絵を使用しています。

独自素材のCC BY 4.0適用範囲は[このフォルダーのLICENSE.md](#license)に明記しています。

#### 音声と動画

[`preview/self-introduction.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/self-introduction.mp4) 内の合成音声はCC BY 4.0対象外です。VOICEVOXと春日部つむぎの利用規約に従ってください。公式規約のVOICEVOX節には「二次配布、自作発言」の禁止があるため、合成音声WAV単体は公開物に同梱しません。動画作品としての利用と音声素材の配布を分けています。独自映像を自由に再利用する場合は無音版 [`preview/self-introduction-silent.mp4`](https://github.com/tyamada/koyomi-live2d/blob/804543a4720d95f1b318138336ce4f962e1cec5f/preview/self-introduction-silent.mp4) を利用できます。

利用者自身の音声生成手順は[音声の追加](https://github.com/tyamada/koyomi-live2d/blob/bd3376b02a7b0ff1bca86903e3ba0b891ed6aff1/audio/README.md)を参照してください。

- [VOICEVOX ソフトウェア利用規約](https://voicevox.hiroshiba.jp/term/)
- [VOICEVOX Q&A](https://voicevox.hiroshiba.jp/qa/)
- [春日部つむぎ 公式サイト（規約案内）](https://tsumugi-official.studio.site/rule)

クレジット例：`音声：VOICEVOX:春日部つむぎ`

音声ソフト、音声ライブラリ本体、Live2D SDK・Editor・Viewer本体、改変したViewerの実行ファイルは同梱していません。こよみの外見は春日部つむぎの公式キャラクター画像ではありません。

参照確認日：2026-11-23。

#### Live2D

配布物は独自の素材とモデルデータで、Live2D社のサンプル素材・SDKコード・Core・アプリ本体を含みません。CC BY 4.0は独自の創作部分に適用し、Live2D社のソフトウェアや商標には適用しません。EditorやSDKを使う際は各ソフトウェアの契約も別途確認してください。

- [Cubism Editor使用許諾契約](https://www.live2d.com/eula/live2D-editor-software-license-agreement_jp.html)
- [Cubism Core使用許諾契約](https://www.live2d.com/eula/live2d-proprietary-software-license-agreement_jp.html)

確認結果：Editorの一般ユーザー等向けFREE版は営利・非営利の出力用途を認めています（2.1.4.5）。モデルデータのCC BY 4.0許諾はアプリ・SDKの使用契約を代替しません。


v32右45度の開発試作では横顔の見える輪郭・髪・耳・鼻にもAI生成・補完を用いています。上記の元絵の画素保持の説明はこの新規横顔へ一律に適用しません。[v32個別クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v32-profile-rig/CREDITS.md)と[確認動画・制限](https://github.com/tyamada/koyomi-live2d/blob/bb2f1a41f7bd31dd85da2e14f41106979e22f098/development/v32-profile-rig/README.md)を参照してください。


v33はv31の原画を再利用し、隠れる首と髪の下描きを既存SVGから補完しました。新規の横顔生成は行っていません。[v33のクレジットと音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v33-smooth-turn/CREDITS.md)。制作・実行確認はCubism 5.3.05。


v34ではv33の35層を保持し、元の肌・髪の画素をSVGで切り出した2層を追加しました。今回の新規画像生成はありません。[v34クレジット・音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v34-depth-study/CREDITS.md)。


v35は既存の37層原画を保持した左向き変形の土台版で、新規画像生成はありません。[v35のクレジットと音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v35-left-turn-study/CREDITS.md)。


v36は既存原画から切り出した肌・横髪の2層を追加し、新規画像生成はありません。[クレジットと音声の例外](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v36-left-depth-study/CREDITS.md)。


v37の3枚の右横顔素材は組み込み画像生成ツールで作成し、8層へ分割した試作です。音声は含みません。[生成方針・クレジット](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v37-right80-study/generation-notes.md)。


現在配布のv38は採用音声I（VOICEVOX:春日部つむぎ）を確認動画に使用。音声はCC BY 4.0対象外で、単体WAVは同梱しません。調声JSONと独自映像・モデル等の適用範囲は[現在の利用条件](#license)と[クレジット](#credits)を参照してください。

<a id="restore-koyomi-688"></a>
## 開発版の素材と制作処理を同じ作業フォルダーに戻す

実行モデルや原画、検証結果は[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development)から取得できます。モデルを使う場合は各版のフォルダー一式とその版の利用条件を確認してください。旧版の配布ZIPに同梱された条件は、旧版の文書で確認してください。

制作時の相対パスが必要な場合は、以下を `restore.py` として保存し、Python 3 と Git のある環境で実行します。引数は順に、旧リポジトリ、新リポジトリ、まだ存在しない復元先です。両方のリポジトリに下記の固定コミットが必要です。履歴を省略したコピーやダウンロードしたZIPだけでは実行できません。

```sh
python3 restore.py ./manga-prompt-kit ./koyomi-live2d ./koyomi-work
```

新側の同一パス・同一内容の688件と、[移行前の旧版](https://github.com/tyamada/manga-prompt-kit/tree/7c8ebc1d63e7c040cf020839a6741d49ec2b3dd4/live2d/koyomi)の85件を `koyomi-work/live2d/koyomi/` に復元します。引継ぎ文書は旧版を使います。各ファイルを読み戻して旧版のGitオブジェクトIDと照合します。途中で止まった場合は原因を確認し、別の空きパスを指定してください。

<details>
<summary>復元用のPythonコード</summary>

```python
from pathlib import Path
import subprocess, sys

old, new, dest = map(Path, sys.argv[1:])
before = '7c8ebc1d63e7c040cf020839a6741d49ec2b3dd4'
published = '33557dd1f8d58ab2c6560c94f8538d3e4f25fff9'
prefix = 'live2d/koyomi/'

def git(repo, *args):
    return subprocess.check_output(['git', '-C', repo, *args])

def files(repo, ref, *paths):
    for row in git(repo, 'ls-tree', '-rz', ref, '--', *paths).split(b'\0'):
        if row:
            meta, name = row.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            if kind == 'blob':
                yield name.decode(), (mode, oid)

source = dict(files(new, published))
original = dict(files(old, before, prefix))
dest.mkdir()
moved = 0
for name, (mode, oid) in original.items():
    rel = name[len(prefix):]
    use_new = rel != 'handoff-prompts.md' and source.get(rel, ('',''))[1] == oid
    data = git(new if use_new else old, 'cat-file', 'blob', oid)
    file = dest / name
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('xb') as f:
        f.write(data)
    if mode == '100755':
        file.chmod(0o755)
    if git(old, 'hash-object', '--no-filters', str(file.resolve())).decode().strip() != oid:
        raise ValueError(name)
    moved += use_new
if (len(original), moved) != (773, 688):
    raise ValueError('対象件数を確認してください')
print('復元・照合完了', len(original), '新公開元から', moved)
```

</details>

### 制作処理を使う前の確認

復元先の `development/` を基準にします。元の公開ファイル773件の配置と内容を照合済みです。以下の処理の再実行や、Cubism・VTube Studioでの再検証は行っていません。

| 対象 | 入力と注意点 |
|---|---|
| 全身原画版v3・v6・v9 | 各版の `source/layers/` を同じ版の処理と一緒に使います。v6・v9の実行モデル組み立てには、それぞれv5・v8の元モデルも必要です。 |
| 全身原画修正版v24 | `art-revision-v24/build.sh` はv3・v6・v9のレイヤーとv24の `verification/edge-fit.tsv` を使います。別途、原画修正版v1の部品表、v5の前処理、v23の実行モデル、必要に応じて全身原画版v8の手の素材を用意します。検証には原画修正版v1の `check_core.py` やv4の比較処理も必要です。CubismとJavaの場所は `CUBISM_DIR` と `JAVA_BIN` で指定できます。 |
| フェーズ2.5 | 版ごとに原画、実行モデル、検証資料を同じ階層に戻します。指立てv23の2処理とv50の3処理が読み込む `point_frame_review` はこの一式に含まれません。使用時は当時のモジュールを別途用意してください。 |
| VTS版v27 | 袖の切り出し処理には、引数で指定する元モデル、画像と `cutouts/`、CubismとJavaの環境が必要です。既存モデルへの上書きを避け、復元先の作業用コピーで実行してください。 |

復元先で旧版の照合表を使う際は、各表のあるフォルダーから `shasum -a 256 -c SHA256SUMS` を実行します。分割された編集原本の照合は結合・展開後に行います。

### 制作処理と照合表の保管後に確認する方法

制作・検証処理29件と版別照合表4件は保管済みです。[削除直前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development)では、688件を移行した後の版別照合表を確認できます。上の復元コードで得られる移行前の版には、その時点の照合表を使用してください。

最後の6件は[削除直前のルート照合表](https://github.com/tyamada/manga-prompt-kit/blob/993c5de922f6645d3421269684d0564bd07879b2/SHA256SUMS)で照合できます。制作依頼の原文と画像生成指示は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/e526b3da3492f903f4ceac4ec48ce14a1b8094e3/handoff-prompts.md)を参照してください。

3Dボーンv2のr13・r22、VTS版v3、表情の中間形状の編集原本4件（分割ZIPを含む5ファイル）は非公開で保管しています。旧公開元の現行版から削除した後も、過去の公開コミットから取得できる場合があります。

分割ZIPは各断片のままで照合します。結合・展開したCMO3は[展開後の照合表](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/expression-bridge-middle-refined/editable/SHA256SUMS)を使います。

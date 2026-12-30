# 小坂こよみ 全身原画版 v6

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v6)から取得できます。実行前に[制作時の配置と依存関係](../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/BuildFresh.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v6/source/BuildFresh.java) · [source/assemble_runtime.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v6/source/assemble_runtime.py) · [source/extract_reference_parts.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v6/source/extract_reference_parts.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v6)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

[編集用CMO3](https://raw.githubusercontent.com/tyamada/koyomi-live2d/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v6/koyomi-illustration-v6.cmo3) · [VTube Studio用 SDK 5.0 改訂版ZIP](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v6/koyomi-illustration-v6-vts-sdk50-migration-r1.zip) · [移行前のSHA-256](https://raw.githubusercontent.com/tyamada/koyomi-live2d/bc689166f1b9cf25bb48416e043e8de85f407443/development/illustration-fullbody-v6/koyomi-illustration-v6-vts-sdk50-migration-r1.zip.sha256) · [ランタイム入口](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v6/runtime/koyomi-illustration-v6/koyomi-illustration-v6.model3.json) · [導入手順](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v6/runtime/koyomi-illustration-v6/INSTALL.md)

編集原本は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/development/illustration-fullbody-v6/README.md)に移行しました。Mac版Cubism Editor 5.3.05 FREE版でコピーを開いた際、全32メッシュの原画参照が自動復旧されました。FREE版の保存制限により、復旧後の保存と再読み込みは未検証です。原本のSHA-256は[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/c3c3177f3a4a55f374269692337e2fb40b4fd8e3/SHA256SUMS)で確認できます。

新公開元の改訂版（migration-r1）は、旧ZIP内の `LICENSE.md` を更新したものです。モデルとモーションは同じです。照合には改訂版のSHA-256を使用してください。

[v5の始点・中間点・終点の立ち絵40ポーズ](../illustration-fullbody-v5/intent-pose-sheets/README.md)を基準に、v5を残したまま次の開発版に反映しました。

| 動作 | v6で反映した姿勢 | 同じ画角の比較 |
| --- | --- | --- |
| 手振り | 右ひじを体側へ寄せ、手を顔の近くで振る | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/wave-comparison.jpg) |
| 指立て | 上腕を体側へ寄せ、ひじを深く曲げて指を掲げる | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/point-comparison.jpg) |
| ガッツポーズ | ひじを外へ張りすぎず、こぶしを肩の近くに上げる | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/fist-comparison.jpg) |
| 説明 | 立ち絵から切り出した上向きの手のひらを使う。返す途中も不透明な手を残す | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/gesture-present-comparison.jpg) |
| お礼 | 下向きの目を使い、左右の手と袖口を太ももの前へ寄せる | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/gesture-thanks-comparison.jpg) |
| 待機時の重心移動 | 腰に連動して左右のひざを動かし、足元を固定する | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/idle-weight-comparison.jpg) |
| 自己紹介 | 手振り・指立て・ガッツポーズに同じ腕の変更を反映 | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/introduction-comparison.jpg) |
| 説明・お礼・待機の通し | 手の向き、視線、両手とひざの動きを通しに反映 | [5姿勢](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/gestures-showcase-comparison.jpg) |

[6動作のv5・v6比較動画（無音）](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v6/preview/koyomi-v5-v6-poses-comparison.mp4) · [比較一覧1](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/overview-1.jpg) · [比較一覧2](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/comparisons/overview-2.jpg) · [Cubism Core測定](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/verification/verification-v6-geometry.json)

Cubism Coreでv5とv6を同じ固定画角・倍率・モーション時刻で描画しました。3つの身振りの代表姿勢では、右ひじの関節中心が原画座標で約64〜68px体側に寄りました。単独モーションのおじぎ・説明・3つの身振りで、左右の上腕・前腕の長さを維持しています。待機中にひざは最大約13.3原画px動き、靴周辺の頂点は固定されています（浮動小数点の差は0.001原画px未満）。

## Mac版VTube Studioでの確認

[採用音声I付き実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v6/preview/koyomi-illustration-v6-native-voice-i.mp4) · [チャプター字幕](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/illustration-fullbody-v6/preview/koyomi-illustration-v6-native-voice-i.vtt) · [実機のコマ送り](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/preview/v6-native-frames.jpg) · [実機検証記録](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v6/verification/verification-v6-native.json)

| 時刻の目安 | 内容 |
| --- | --- |
| 0:00 | 腰とひざの重心移動 |
| 0:07 | 手のひらを返して説明 |
| 0:11 | 視線と両手を下げるお礼 |
| 0:13 | 採用音声I付きの自己紹介（手振り・指立て・ガッツポーズ） |
| 0:23 | 採用音声I付きの説明・お礼・重心移動 |
| 0:33 | 待機への復帰 |

Steam版VTube Studio 1.35.10で公式APIにより、モーション、6表情の切り替えと解除、待機への復帰を確認しました。2本の通しモーションの口パク・左右のまばたき・呼吸のカーブはv5と同一です。実機動画はウィンドウとアプリ音声の同時録画原本で、動画側で同期補正を行っていません。採用音声Iの冒頭・中盤・終盤を収録音声と波形照合しました。実カメラ、マイク、物理キーの入力は未検証です。

モデル・独自の素材・モーション・映像部分は権利を有する範囲で[CC BY 4.0](../../../koyomi-legacy.md#license)です。動画の音声は **VOICEVOX:春日部つむぎ（採用音声I）** で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [春日部つむぎの利用規約](https://tsumugi-official.studio.site/rule)

[制作処理](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/illustration-fullbody-v6/source/BuildFresh.java)で使う[原画と部品表](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v6/source)には、立ち絵から切り出した手のひらと下向きの目を同梱しています。

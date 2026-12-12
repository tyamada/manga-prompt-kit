# 瀬尾凪 全身原画v3 表情・追従試作v19

[v18](../nagi-fullbody-new-art-v3-tracking-v18/)を基に、「あいさつ」の約1.25秒で画面左の前腕袖に見えた薄い重なりを修正しました。

- [同じ固定画角の全身・前腕袖の通し比較](preview/v18-v19-wave-sleeve-comparison.mp4)
- [1.25秒とその前後の拡大比較](preview/v18-v19-wave-sleeve-closeups.png)
- [Cubism Coreの検証記録](preview/v19-verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v19.model3.json)

[12月12日の制作振り返りと次回の依頼用プロンプト](../../docs/fullbody-production-review-2026-12-12.md)

## 音声付き紹介動画

[凪v19の音声付き紹介（36.6秒）](preview/nagi-v19-introduction-ritsu.mp4)では、全身と上半身を同時に表示します。冒頭は制作履歴で採用された[ナレーションv2の台本](../voice-audition/narration-v2.txt)と[アクセント試聴版3の合成設定](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を使用しました。後半は[全身トラッキング版v17の紹介](../nagi-fullbody-temple-v17/#動作紹介動画)の台詞を引き継ぎ、左右の重心移動を加えています。

| 動画の開始時刻 | 内容 |
| --- | --- |
| 0:00 | 自己紹介 |
| 0:13.83 | あいさつ |
| 0:18.54 | 説明 |
| 0:22.92 | お礼 |
| 0:27.33 | 左右の重心移動 |
| 0:31.83 | 表情・視線・まばたき |

Cubism Coreでv19のモーションを描画し、合成時の母音区間と音量に合わせて口の開閉と口幅を設定しました。音声は **VOICEVOX:波音リツ**。音声部分には[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの利用規約](https://www.canon-voice.com/terms/)が適用されます。

Windowsでの再生成には下の手順で用意するv19作業先、Cubismの `app` ディレクトリ、Python（NumPy、Pillow）、FFmpeg、VOICEVOX Engineを使います。`python source/make_introduction.py <v19作業先> <Cubismのapp>` を実行します。稼働中のエンジンの既定接続先は `http://127.0.0.1:50021` です。直接起動する場合は `--engine <VOICEVOX Engineのrun.exe>` を指定できます。音声は作業先に、動画は `preview/` に保存します。

## 修正と確認

袖から胴を横切る薄い線は、上下2枚に分かれたArtMeshが接する高さに出ていました。「あいさつ」で使う72コマで上下を一枚にまとめました。約1.25秒の前後では、同じ袖の内側から色を取り、外側に重なっていた陰影を一筋に整えました。この陰影修正では素材のアルファを保ち、手首やひじの座標とモーションのキーはv18と共通です。

Cubism Coreで動作開始の0.5秒前から待機復帰後まで、30 fps・116コマを同じカメラと表情入力で比較しました。約1.25秒では、薄い横線があった行の明るさの突出が隣接行に対して平均26.774から0.044に減りました（RGB各チャンネル0〜255）。全区間で靴底の高さは一定で、待機復帰直後と比較動画の最後は開始前と同じ描画でした。「説明」「お礼」「左右の重心移動」の各5姿勢では、v18との色差は全チャンネルで最大1階調でした。

比較動画は無音です。Mac版VTube Studioでの再生は未確認です。

## 再生成

1. [v18の再生成手順](../nagi-fullbody-new-art-v3-tracking-v18/#再生成)に沿ってv18作業フォルダーを用意します。
2. `python source/prepare_v19.py <v18作業先> <v19作業先>` で描画素材を更新します。ひじと手首の参照座標は [wave-forearm-guide.json](source/wave-forearm-guide.json) に保存しています。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)の作業フォルダーにv19作業先を指定し、CMO3とSDK 5.0ランタイムを書き出します。
4. `python source/verify_v19.py <v19作業先> <Cubismのapp>` で比較画像・動画と検証結果を保存します。CMO3とVTube Studio確認用ZIPはv19作業先にあります。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

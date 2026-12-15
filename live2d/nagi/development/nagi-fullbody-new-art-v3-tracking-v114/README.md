# 瀬尾凪 全身原画v3 表情・追従 v114

[v113](../nagi-fullbody-new-art-v3-tracking-v113/)を保全し、[新規全身原画16枚](../nagi-fullbody-new-art-v3-v112-key-art-v1/)のキーポーズと、その前後の動きを確認できる通しモーションを追加した。

[波音リツの音声付き比較動画（左 v113、右 v114）](preview/v113-v114-continuity-ritsu.mp4) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v114.model3.json) · [原画の重ね合わせとパーツ](../nagi-fullbody-new-art-v3-tracking-v113/art-fit/)

[2〜9秒と顔の左右往復の途中姿勢の全身原画41枚](../nagi-fullbody-new-art-v3-v114-intermediate-art-v1/)

## 通し再生

| 動画時刻 | 内容 |
| --- | --- |
| 0.00秒 | 採用済みナレーションを再生。口形も同じ時刻から開始 |
| 0.50秒 | あいさつ。動作内0.27、1.20、1.77秒の袖と後ろ髪 |
| 3.50秒 | 説明。動作内0.83秒の指先とひじ下 |
| 6.60秒 | お礼。動作内1.23、1.67秒の肩・後ろ髪・胸元 |
| 9.57秒 | 左右の重心移動。動作内0.57、1.23秒の袖口と指先 |
| 13.27秒 | 顔の左右往復。動作内0.57、2.13秒の向きと、通過する−12°・＋12° |
| 16.47秒以降 | 無音で両目閉眼、最大開口、待機復帰 |

「少し考える」「静かに驚く」は入りと戻りに段階を設け、発話中の口形には採用ナレーション用の開閉と口幅のカーブを使用した。個別に使う表情ファイルにも入り・戻りの時間を設定した。通常の4動作は既存のイベント時刻を保ち、各姿勢で切り出した袖・手・髪などの補正を前後の作画に緩やかに配分した。顔の左右往復では、原画のある2時点とその前後の角速度を調整した。姿勢の補正範囲と反映先は[記録](preview/key-continuity.json)に記載した。

VTube Studioで通しモーションを再生するには、全身表示ボタン5で画角を設定し、ボタン6「全姿勢・音声確認」を押す。音声WAVはモデル・配布ZIPに同梱していない。

## 検証

Cubism Coreの比較は567コマ。両版の靴の範囲はすべて一致し、最終フレームは開始姿勢に戻った。2コマ間隔の顔領域の画素差では、最大値が10.78から10.33に下がり、95パーセンタイルは8.79から8.83だった。これは速く動く区間も含む数値で、動作全体の見た目は動画で比較できる。

Windows版VTube Studio 1.35.10で、両版とも全身表示ボタン5から同じ位置・倍率に揃え、画面ボタン6で通し再生した。カメラ・マイク入力を使わず、波音リツのWAVをローカルで並行再生し、画面で左右の片目閉じ、両目閉眼、発話中の開閉や口幅、待機復帰を確認した。[VTube Studioの画面収録（左 v113・右 v114、無音）](preview/vts-v113-v114-continuity.mp4)は、両方の収録を開始位置のまま横に並べたもの。音声と口形の厳密な時間照合には、共通の開始0秒で書き出した上の比較動画を使用した。[VTube Studio再生記録](preview/vts-playback-events.txt)

[波音リツの採用音声（アクセント試聴版3）の合成設定](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を使った。比較動画では承認済み13.002667秒のWAVと描画を共通の0秒に置き、音声や映像の速度変更・時間シフトを加えていない。出力の音声と原音を1・5・10秒からそれぞれ1秒間照合し、いずれも計測差は0サンプルだった。[描画と音声の検証結果](preview/continuity-verification.json)

## 再生成

1. [v113の再生成手順](../nagi-fullbody-new-art-v3-tracking-v113/#再生成)でモデル素材、原画の切り出し、比較用描画を用意する。
2. `python source/prepare_v114.py <v113作業先> <v114作業先> preview/key-continuity.json` で前後の作画とキーを調整する。
3. `source/build.ps1 -BuildDirectory <v114作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とSDK 5.0のデータを生成する。
4. `python source/package_v114.py <v113のruntime> <v114作業先> runtime <旧版のVTube Studio確認用フォルダー>` でランタイムとZIP、および比較用モーションを用意する。
5. `python source/verify_v114.py <v113のruntime> runtime <採用済みWAV> <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較動画を作る。

映像は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

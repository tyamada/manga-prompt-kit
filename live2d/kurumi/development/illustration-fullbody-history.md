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

### 配布設定のカメラ・マイク割り当て

v10・v11の配布ZIPに含まれる `.vtube.json` の `ParameterSettings` を照合しました。下表の入力と出力の組み合わせは両版で同じです。

| カメラ追従の項目 | VTube Studioの入力 → Live2Dの出力 |
| --- | --- |
| 顔の向き・傾き | `FaceAngleX / Y / Z` → `ParamAngleX / Y / Z` |
| 左右のまばたき | `EyeOpenLeft / Right` → `ParamEyeLOpen / ParamEyeROpen` |
| 左右の眉 | `BrowLeftY / RightY` → `ParamBrowLY / ParamBrowRY` |
| 視線 | `EyeRightX / Y` → `ParamEyeBallX / Y` |
| 口の開閉と口形 | `MouthOpen` → `ParamMouthOpenY`、`MouthSmile` → `ParamMouthForm` |
| 左右の笑い目 | `MouthSmile` → `ParamEyeLSmile / ParamEyeRSmile` |
| 胴体の傾き | `FacePositionX / Y` → `ParamBodyAngleX / Y`、`FaceAngleZ` → `ParamBodyAngleZ` |

マイク由来の `VoiceVolume`、`VoiceVolumePlusMouthOpen`、`VoiceFrequency` などを使う割り当ては両版の配布設定にありません。口の開閉にはカメラ追従の `MouthOpen` が割り当てられています。

実機では、通常表示中の顔の向き・まばたき・口の開閉への反応、マイク入力の検出と発声時のモデルの反応、全身原画を切り替える3モーションの再生中と終了直後にそれらの反応がどう見えるかを未確認です。上の実機確認で記録したのは、モーション再生と通常表示への復帰です。

### 後日のカメラ・マイク追従テスト手順

**準備。** [v10](illustration-fullbody-v10/README.md) と [v11](illustration-fullbody-v11/README.md) の配布ZIPを使います。VTube Studioの版、使用機器、マイクのゲインとカットオフ、各ZIPのSHA-256を控えます。同じカメラ・マイク、照明、顔までの距離と全身画角を使い、正面・開眼・閉口でカメラを校正します。各モデルの表情を解除し、配布時の入力割り当てで比較します。

1. **通常表示で基準を取る。** カメラを有効、マイクを無効にします。正面で静止してから、顔を左右に向ける、まばたきをする、無音で開口して閉じる、の順に行います。顔の検出状態に加え、VTube Studioの入力値、対応するLive2D出力値、画面に見える反応を確認します。
2. **モーション再生中と終了直後で繰り返す。** 各版で `Guts Pose`、`Idle Weight Shift`、`Smiling Greeting` を1種ずつ再生します。短いモーションでも比較できるよう、顔の向き・まばたき・開口は別々の試行にします。再生中の試行は原画の表示中、終了直後の試行はモーションの設定上の終了時刻を過ぎ、原画選択値が通常表示の `0` に戻った直後に、通常表示と同じ動作を行います。操作が測定区間に入らなかった場合は取り直します。顔の入力値が変化していても、原画表示中の見た目に反映されるかは画面で別に判定します。
3. **マイクを単独で確認する。** 正面・閉口のまま、マイクを有効にして一定の短いテスト音声を外部スピーカーから入力します。無音時と発音時の `VoiceVolume` を比べ、マイク入力の検出とモデルの口の動きは別々に記録します。通常表示・再生中・終了直後で同じ音量と距離を使い、口を動かしていないことはカメラ側の `MouthOpen` でも確認します。続いて実際に短く発声し、マイクを有効にした試行と無効にした試行を比べます。発声時に口が開いたことだけで、マイクがモデルを駆動したとは判定しません。

| 比較区間 | 記録する基準 |
| --- | --- |
| 通常表示 | 再生前で `ParamKurumiPoseArt = 0`。同じ動作と入力に対する基準応答を記録。 |
| モーション再生中 | 再生時刻と `ParamKurumiPoseArt` を照合し、原画表示中（値が `0` 以外）の応答を記録。 |
| 終了直後 | 設定上の再生終了と値の `0` への復帰のうち遅い方を起点とし、0〜0.5秒と0.5〜2秒を分けて応答と復帰時刻を記録。 |

各試行で「版・モーション名・区間・入力の種類・入力値・出力値・画面上の反応」を時刻付きで記録します。顔が検出されなかった場合や、テスト音声を検出できなかった場合は、その試行を判定対象から外して理由を記録します。公式APIで計測する場合は `FaceFound`、`InputParameterList`、`Live2DParameterList` を使います。音声やカメラ映像を保存せずに、計測値とモデルの観察結果で記録できます。[VTube Studio公式API](https://github.com/DenchiSoft/VTubeStudio#checking-if-face-is-currently-found-by-tracker)

#### 計測区間を決めるための配布データ上の時刻

以下は公開ZIP内のモーション定義から読み取った設定値です。いずれもループ無効で、終了前に原画選択値を `0` にするキーがあります。実機で終了直後を計る際は、この最後のキーだけを起点にせず、上の表の基準を使います。

| モーション | v10 通常表示に戻るキー／再生終了（秒） | v11 通常表示に戻るキー／再生終了（秒） |
| --- | ---: | ---: |
| Guts Pose | 1.80／1.95 | 1.63／1.80 |
| Idle Weight Shift | 4.60／4.75 | 3.65／3.80 |
| Smiling Greeting | 1.68／1.83 | 1.45／1.65 |

<a name="v10-v11-tracking-record"></a>

### 実機テスト記入表

測定日（JST）：＿＿　VTube Studio版：＿＿　カメラ・マイク：＿＿　マイクのゲイン／カットオフ：＿＿

入力の種類ごとに該当行を複製し、顔の向き・まばたき・無音での開口・閉口したままのテスト音声・発声（マイク有効／無効）を別々に記録します。入力と出力は `パラメーター名: 基準値 → 動作時の値` の形式で記入します。時刻は再生開始からの経過秒を記録し、終了直後は設定上の再生終了と `ParamKurumiPoseArt` の `0` への復帰のうち、遅い方から数えます。入力を検出できなかった場合は、備考に理由を記入します。

#### v10

配布ZIPのSHA-256：＿＿

| 区間 | モーション | 試行・時刻 | 入力値（VTube Studio） | 出力値（Live2D） | 画面上の反応 | 備考 |
| --- | --- | --- | --- | --- | --- | --- |
| 通常表示 | — | | | | | |
| 再生中 | Guts Pose | | | | | |
| 終了直後（0〜0.5秒） | Guts Pose | | | | | |
| 終了直後（0.5〜2秒） | Guts Pose | | | | | |
| 再生中 | Idle Weight Shift | | | | | |
| 終了直後（0〜0.5秒） | Idle Weight Shift | | | | | |
| 終了直後（0.5〜2秒） | Idle Weight Shift | | | | | |
| 再生中 | Smiling Greeting | | | | | |
| 終了直後（0〜0.5秒） | Smiling Greeting | | | | | |
| 終了直後（0.5〜2秒） | Smiling Greeting | | | | | |

#### v11

配布ZIPのSHA-256：＿＿

| 区間 | モーション | 試行・時刻 | 入力値（VTube Studio） | 出力値（Live2D） | 画面上の反応 | 備考 |
| --- | --- | --- | --- | --- | --- | --- |
| 通常表示 | — | | | | | |
| 再生中 | Guts Pose | | | | | |
| 終了直後（0〜0.5秒） | Guts Pose | | | | | |
| 終了直後（0.5〜2秒） | Guts Pose | | | | | |
| 再生中 | Idle Weight Shift | | | | | |
| 終了直後（0〜0.5秒） | Idle Weight Shift | | | | | |
| 終了直後（0.5〜2秒） | Idle Weight Shift | | | | | |
| 再生中 | Smiling Greeting | | | | | |
| 終了直後（0〜0.5秒） | Smiling Greeting | | | | | |
| 終了直後（0.5〜2秒） | Smiling Greeting | | | | | |

<a id="art-revision-six-expressions-vts-check"></a>

## 原画修正版 6表情のVTube Studio実機確認

2026年12月11日（JST）、macOSのVTube Studio 1.35.10に、[原画修正版v1](art-revision-v1/README.md)を土台にした6表情版 `kurumi-art-expressions-v1`（SDK 5.0）を導入しました。起動時に通常顔を確認し、笑顔・笑い・得意げ・驚き・困り顔を一つずつ表示しました。各試行の後に「通常」を操作し、次の表情を選ぶ前に通常顔へ戻ったことを画面とホットキーのログで確認しました。

| 表情 | 表示時に確認した変化 | 通常顔への復帰 |
| --- | --- | --- |
| 通常 | 開眼・閉じ口の微笑みを基準として表示 | 解除後の比較基準 |
| 笑顔 | 目を開いたまま、口を横に開いて笑う | 確認済み |
| 笑い | 両目を閉じ、口を開けて笑う | 確認済み |
| 得意げ | 目を細め、口角を上げる | 確認済み |
| 驚き | 目を見開き、口を小さく丸く開く | 確認済み |
| 困り顔 | 眉頭を上げ、口を小さく結ぶ | 確認済み |

[表情表示と通常顔への復帰の実機比較画像](art-revision-v1/preview/six-expressions-vts-native.png)。試験に使用したVTube Studio用ZIPのSHA-256は `17cd2ec95e6a91affcfe14502b0ed52254c12821b90fdaff7a900467c9f1291f` です。比較画像はVTube Studioのモデル表示を使用しています。

[6表情版のVTube Studio用モデル・Cubism編集原本・再生成用ソース](art-revision-v1/six-expressions/README.md)

### 後日の実機確認項目

- **表情を表示したままのまばたき（未確認）**。通常顔と各表情で、実カメラの `EyeOpenLeft`・`EyeOpenRight` と、モデルの `ParamEyeLOpen`・`ParamEyeROpen`、画面上の目の開閉を照合します。左右を別々に確認し、細める表情では開眼入力への倍率が効き、閉眼入力で閉じるかを見ます。「笑い」は両目を閉じた表情のため、意図した閉眼が続くかを別に確認します。
- **表情を表示したままの発話追従（未確認）**。通常顔と各表情で、無音時と短く発声したときの `VoiceVolumePlusMouthOpen`、モデルの `ParamMouthOpenY`、画面上の口を照合します。笑顔・笑い・驚きは表情による開口があるので、発声で追加の開口が生じ、発声後は表情の口形へ戻るかを確認します。必要に応じてマイクの有効・無効で反応を比較し、カメラによる開口と区別します。

今回の確認は表情の表示と解除までです。Cubism Coreでの合成入力による事前確認とは別に、上記2項目を実カメラ・マイクで確認します。

<a id="art-revision-weight-shift-idle-return-vts-check"></a>

## 原画修正版 左右の重心移動の待機復帰修正

画面右へ寄る原画05・06では、腰帯とリボンの横位置および足の接地位置を保ち、シャツ・リボン・胸元・スカートの輪郭を待機原画に合わせました。この2枚を使い、画面右へ寄る区間と中央へ戻る区間を補間し直しました。

### 待機直前に拳を上げる姿勢が混ざった原因と修正

修正前の `kurumi-art-expressions-shift-art-v2` は、重心移動・ガッツポーズ・笑顔のあいさつで原画選択用の `ParamKurumiExtraPose` を共用していました。VTube Studioの実機ログでは、重心移動の終了直前に値が42.88から12.26を経て0へ戻りました。途中の12.26はガッツポーズの範囲（2〜30）にあり、画面左側の腕を曲げて拳を上げる原画が録画の2フレームに表示されました。モーションの終端で通常待機には戻りましたが、この切り替わりが見える状態でした。

復帰修正版 `kurumi-art-expressions-shift-idle-fix` では、重心移動の原画選択を `ParamKurumiWeightPose` に分けました。開始と終了では、待機原画と同じ立ち絵の上で専用の表示パラメーター `ParamKurumiWeightGate` を切り替えます。戻りで中央の原画に達する4.41秒から通常待機へ移行し、姿勢パラメーターが既定値に戻る前に重心移動の原画を非表示にします。原画05・06、足元のメッシュ、左右移動の補間とタイミングを引き継ぎ、設定上の全長は4.80秒です。

### VTube Studio実機での再確認

2026年12月11日（JST）、macOSのVTube Studio 1.35.10にSDK 5.0用の復帰修正版を読み込み、「左右の重心移動」を2回再生しました。画面の録画とローカルAPIの出力を照合しました。pxは実機録画上の画素、時刻はホットキーを実行してからの経過時間です。

| 試行 | 足の接地 | 画面右へ寄る途中と右寄りの衣装 | 待機への復帰 |
| --- | --- | --- | --- |
| 1（460フレーム） | 両靴とも上下・左右のずれを検出せず（計測値0 px） | 目立つ輪郭の急変なし。胸の外幅の隣接フレーム差は最大2 px、スカート中央の裾の上下差は0 px | 約4.63秒で表示パラメーターが0になり、拳を上げる姿勢を挟まず通常待機へ復帰 |
| 2（459フレーム） | 両靴とも上下・左右のずれを検出せず（計測値0 px） | 目立つ輪郭の急変なし。胸の外幅の隣接フレーム差は最大2 px、スカート中央の裾の上下差は0 px | 約4.56秒で表示パラメーターが0になり、拳を上げる姿勢を挟まず通常待機へ復帰 |

両試行とも共通の `ParamKurumiExtraPose` は再生開始前から終了後まで0でした。足元は開始前の靴の画像と各フレームを照合しました。確認範囲は、左右の重心移動の再生と通常待機への復帰です。

実機確認に使用したVTube Studio用ZIPのSHA-256は `a7747ed6ea974c53d0c2c422004e75817bcfd58e44e994e80c36293a7d86d6e7` です。

<a id="art-revision-voiced-motion-introduction"></a>

## 原画修正版 音声入り動作紹介

2026年12月11日（JST）、三輪くるみの全身モデルを、四国めたんのナレーションで紹介する29.5秒の動画を制作しました。全編で全身を左に置き、右には動作に応じて上半身、腰・足元、顔の拡大を表示します。

[小坂こよみ全身原画版v9の字幕](../../koyomi/development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.vtt)では、自己紹介、手振り、手のひらを上に向ける説明、おじぎの後に、口の動きと重心移動を紹介します。[瀬尾凪全身トラッキングv17の制作記録](../../nagi/development/nagi-fullbody-temple-v17/README.md#動作紹介動画)では、同じ流れで身振りを紹介し、最後に顔の向き、視線、まばたきを拡大します。くるみ版はこの流れと全身・拡大を並べる画面構成を参考に、指差しを手振りの後に加え、終盤は足元を保つ左右の重心移動と待機への復帰を見せてから顔と表情を拡大します。

| 開始時刻 | 紹介する内容 |
| --- | --- |
| 0.00秒 | 自己紹介 |
| 3.20秒 | 手振りであいさつ |
| 6.80秒 | 指差し |
| 10.40秒 | 手のひらを上に向けて説明 |
| 14.80秒 | お礼のおじぎ |
| 18.70秒 | 左右の重心移動と待機復帰 |
| 23.70秒 | 顔の左右向き、まばたき、口の動き |

[音声入り動画（MP4）](art-revision-v1/introduction/kurumi-live2d-motion-introduction.mp4) · [日本語字幕（WebVTT）](art-revision-v1/introduction/kurumi-live2d-motion-introduction.vtt) · [台本](art-revision-v1/introduction/kurumi-live2d-motion-introduction-scenario.md)

[待機復帰修正版](#art-revision-weight-shift-idle-return-vts-check) `kurumi-art-expressions-shift-idle-fix` の映像をCubism Coreで描画しました。ナレーションから口の開きと字幕を同じ時間軸に配置し、全身原画を表示する区間は原画の口形を優先します。1280 × 720、30 fpsの動画を全尺デコードし、合成元とMP4内の音声を8区間で照合して時間ずれがないことを確認しました。

キャラクター・採用原画は、こまいろ日和 / Komairo Hiyori。音声は新規合成した **VOICEVOX:四国めたん（ノーマル）** で、モデルや独自の映像素材に適用されるCC BY 4.0とは利用条件が異なります。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [四国めたんの利用ガイドライン](https://zunko.jp/guideline.html)

<a id="art-revision-voiced-motion-introduction-mouth-position"></a>

### 紹介動画の口元修正版

2026年12月11日（JST）、音声入り動作紹介の口元を修正しました。閉じ口には原画修正版v1の[待機原画](art-revision-v1/input/idle.png)の短い描線と中央の淡い部分を使いました。開き口は[6表情版の制作ソース](art-revision-v1/six-expressions/kurumi-art-expressions-v1-source.zip)の笑顔・笑いの原画（`input/expressions/smile.png`、`input/expressions/laugh.png`）を参照し、上辺が持ち上がり、下唇が丸く開く形に補間しました。顔の向きや口の開きが変わる途中で描線が薄く見えたため、上唇と口角に限ってコントラストを調整しました。

正面映像では、鼻のハイライトを基準に、閉じ口と大きく開いた口の中心がともに原画より画面左へ約1.5 px寄っていました。顔に対する横方向へ同じ量を補正し、開閉の途中でも同じ補正を適用しました。以下は原画座標に換算した着色部分の概算です。符号は鼻の中心から見た画面上の方向を示します。

| 対象 | 修正前の中心 | 修正後の中心 | 原画の中心・左右端との照合 |
| --- | ---: | ---: | --- |
| 閉じ口（0.10秒） | 0.0 px | +1.5 px | 待機原画と中心、左端 −19 px、右端 +22 pxが一致 |
| 大きく開いた口（0.90秒） | −6.5 px | −5.0 px | 笑顔・笑いの原画と中心が一致。左端 −36 px、右端 +26 pxは笑いの原画と一致 |

ナレーションの音量から毎フレームの開き量を算出し、おじぎと左右の重心移動でも口元が見える間は音声に合わせて開閉することを映像で確認しました。おじぎの最も深い16.3秒前後は、髪が口元を隠します。全編885フレーム（29.5秒、30 fps）をデコードし、位置修正の前後で毎フレームの開き量が一致することを確認しました。初版と修正版のMP4から取り出した音声PCMのSHA-256も一致しました。確認対象は収録済みナレーションへの映像上の追従です。VTube Studioでの実マイク追従は未確認です。

[口元修正版の紹介動画（29.5秒）](art-revision-v1/introduction/kurumi-live2d-motion-introduction-mouth-position.mp4) · [口の位置の修正前後を並べた比較動画（15.93秒）](art-revision-v1/introduction/kurumi-live2d-motion-introduction-mouth-position-comparison.mp4) · [日本語字幕](art-revision-v1/introduction/kurumi-live2d-motion-introduction.vtt) · [台本](art-revision-v1/introduction/kurumi-live2d-motion-introduction-scenario.md)

キャラクター・採用原画は、こまいろ日和 / Komairo Hiyori。音声は **VOICEVOX:四国めたん（ノーマル）** です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [四国めたんの利用ガイドライン](https://zunko.jp/guideline.html)

<a id="art-revision-mouth-vts-v1"></a>

### 口元修正版 v1のVTube Studio用データ

[音声付き紹介動画はYouTubeで一般公開](https://youtu.be/B9i5WSX_iX0)しました。日本語字幕付きです。

紹介動画の口形・描線・位置補正をモデル向けに移植しました。通常の待機と顔の左右向き、おじぎ、左右の重心移動に、口開閉入力に応じた5段階の口形を設定しました。VTube Studio設定では `VoiceVolumePlusMouthOpen` を `ParamMouthOpenY` に割り当てています。おじぎと重心移動のモーションはこの値を上書きしません。最も深いおじぎでは口は髪に隠れます。

Cubism Coreで5段階の入力に対する姿勢別の口元を描画し、動作終了時の姿勢パラメーターも照合しました。VTube Studioでの実マイク・カメラ追従は未確認です。

[モデル詳細と検証](art-revision-v1/mouth-vts-v1/README.md) · [VTube Studio用ZIP](art-revision-v1/mouth-vts-v1/kurumi-art-mouth-vts-v1-sdk50.zip) · [再生成用ソース](art-revision-v1/mouth-vts-v1/kurumi-art-mouth-vts-v1-source.zip)

## 3Dボーン版 v1　おじぎの腕・手の原画合わせ

2026年12月22日、斜めと真横の原画に合わせ、前に出ていた右手と外側に残っていた左手の位置、二の腕・前腕・掌・指の角度を調整しました。VTube Studioで最深姿勢の10指の独立操作と、通常再生を含む11回の足の接地・待機復帰を確認しました。右の巻き袖の外側に薄い二重線、左腕時計の上に肌色の境界が残っています。

[開発版モデル・制作資料・実機確認](3d-bone-v1-bow-art-aligned/README.md)

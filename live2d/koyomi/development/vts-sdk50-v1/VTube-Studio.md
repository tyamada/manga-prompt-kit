# 小坂こよみ VTube Studio 導入手順

旧版のZIPをお持ちの方向けの手順です。このページにはZIP、編集原本、検証素材を同梱していません。利用条件は各ZIP内の `LICENSE.md` を確認してください。

## 復元先を選ぶ

書き出し時のZIP（`koyomi-vts-v1-sdk50.zip`）と設定付きZIP（`koyomi-vts-v1-sdk50-configured.zip`）は、それぞれ別の新しいフォルダーに展開します。表情04〜06は同名でも内容が違います。既存のモデルに上書きせず、版ごとに使ってください。旧配置の `runtime` と `configured` は直接開けません。

| 用途 | ZIP展開後のフォルダー | 復元ツールを使った場合 |
| --- | --- | --- |
| Cubism Viewer（17件） | `koyomi-vts-v1` | `standard` |
| VTube Studio（18件） | `koyomi-vts-v1-configured` | 復元先の `configured` |

Cubism Viewerでは通常版の `koyomi-vts-v1.model3.json` を開き、`motions → IntroductionVoiceI → self-introduction.motion3.json` を再生します。

## VTube Studioで起動する

1. MacでSteam版VTube Studioを起動し、モデル選択画面から `Live2DModels` を開きます。設定付き版の復元先から、`koyomi-vts-v1.vtube.json` と `koyomi-vts-v1.model3.json` が並ぶフォルダー全体をコピーします。既存の同名モデルがある場合は、別のフォルダー名にしてコピー側の `.vtube.json` の最上位の `Name` も区別してください。
2. モデル一覧から `koyomi-vts-v1-configured`（表示名を変えた場合はその名前）を選びます。追従と表情の設定は同梱済みです。再度Auto-Setupを行う場合は、下表に合わせて調整してください。
3. モデル設定でテクスチャの描画と物理演算が有効か確認します。カメラを正面で校正し、左右に軽く向いて戻す、両目を閉じる、片目ずつ閉じる、頭を固定したまま視線を動かす、微笑みながら話す、の順に確認します。

| VTube Studio 入力 | Live2D 出力 | 初期設定の目安 |
| --- | --- | --- |
| `FaceAngleX` / `FaceAngleY` / `FaceAngleZ` | `ParamAngleX` / `ParamAngleY` / `ParamAngleZ` | X・Z入力は−30〜+30、Y入力は−20〜+20、各出力は−30〜+30 |
| `EyeOpenLeft` / `EyeOpenRight` | `ParamEyeLOpen` / `ParamEyeROpen` | 各0〜1、個別に閉眼と全開眼を校正 |
| `EyeRightX` / `EyeRightY` | `ParamEyeBallX` / `ParamEyeBallY` | 入力は各−1〜+1。出力はXが+1〜−1、Yが−1〜+1。両目は共通の視線パラメータで動く |
| `MouthOpen` | `ParamMouthOpenY` | 0〜1 |
| `MouthSmile` | `ParamMouthForm` | 0〜1。0を通常口、1を微笑み側に設定 |

こよみの `ParamMouthForm` は口角と口の形を変えます。v38の表情は正側に笑顔、負側に驚きの形を割り当てています。独立した口幅・微笑み用IDはありません。凪v30で使用した `ParamMouthSmile` はこのモデルの割り当てには使いません。Auto-Setupは左右の開眼を最大1.9、開口を最大2.1、無表情の口の形を−1に設定しました。設定付き版では開眼と開口の出力を各0〜1、口の形の出力を0〜1に調整しました。先に左目だけが笑い目へ切り替わるのを避けるため、追従用の `MouthSmile → ParamEyeLSmile` を外しました。同じIDは自己紹介用モーションから使えます。髪は同梱の物理設定を使います。専用の顔向き用 `ParamProfileR45` は通常の顔の追従に割り当てる必要はありません。

## 表情と紹介モーション

画面ボタン1〜6でノーマル、嬉しい、びっくり、ひらめき、やってみよう！、気づいたを切り替えられます。ボタン7で表情を一括解除します。一度に一つを有効にし、同じ操作で解除して通常の追従を確認します。表情を有効にしたままでもまばたき、視線、口の開閉を確認します。驚きなどの表情が口の形を指定している間も、口の開閉は独立しています。「ひらめき」「やってみよう！」「気づいた」は、Steam版で設定によって視線が固定されたため、設定付きZIPの表情から視線の指定を外しました。

画面ボタン8で自己紹介モーションを再生します。採用音声Iのタイミングに合わせた開閉を含みます。待機アニメーションは空欄にしてください。音声は[採用音声Iの再生成手順](../../audio/README.md)を参照し、使用環境で用意してください。配布ZIPに単体WAVは含まれません。

公式案内は[モデルの読み込み](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models)と[モデル設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings)を参照してください。MacのSteam版1.35.10が生成した割り当てを、Cubism Coreが返すモデルの範囲と照合して調整しました。

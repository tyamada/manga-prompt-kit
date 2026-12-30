# 瀬尾凪 新規全身原画 v1

凪の[採用設定画 v2](../nagi-setting-art-v2/)から、正面の待機全身と4動作の原画を描き起こした開発版です。紺紫の長髪、紫の瞳、白い長袖ブラウス、青緑のリボンと、全身トラッキング v17の冬の室内制服を参照しました。既存のv17は動作と比較映像に使っています。新規モデルのフォルダー・モデルID・画像素材は独立しています。

- [VTube Studio用 ZIP（SDK 5.0）](artifacts/nagi-fullbody-new-art-v1-vts-sdk50.zip)
- [Cubism編集原本（CMO3）](artifacts/nagi-fullbody-new-art-v1.cmo3) · [ランタイム入口（model3.json）](runtime/nagi-fullbody-new-art-v1/nagi-fullbody-new-art-v1.model3.json)
- [待機原画](art/idle.png) · [待機原画の分割PSD](parts/idle.psd) · [全姿勢の原画](art/) · [全姿勢のPSD](parts/)
- [波音リツ音声付き・v17との比較動画](preview/v17-v1-motion-comparison.mp4) · [Coreでの全身確認](preview/core-poses.png) · [顔の確認](preview/core-face.png)

## 原画と接地

各行の4枚は単独の全身イラストです。共通の開始と終了に待機原画を使用します。腰の移動とおじぎの高さを保ちながら、640×1024の共通キャンバスで足裏を揃えました。輪郭比較では青が待機、赤がその姿勢、紫が重なりです。[登録結果](art/registration-result.json)に足裏と靴の水平位置を、[関節ガイド](art/registered-joints.json)に原画上の座標を記録しました。左右は本人から見た方向です。

| 動作 | 描き起こした全身姿勢 | 関節と足 | 位置合わせ前後 |
| --- | --- | --- | --- |
| あいさつ | 肩から上げ始める、右ひじを曲げる、手のひらを見せる、ひじを下げる | 右肩・ひじ・手首、両足接地 | [前](preview/wave-before.png) · [後](preview/wave-after.png) · [輪郭](preview/wave-outline.png) |
| 説明 | 右腕を出す、手のひらを返す途中、上に返した状態、戻し途中 | 右肩・ひじ・前腕・手首、両足接地 | [前](preview/explain-before.png) · [後](preview/explain-after.png) · [輪郭](preview/explain-outline.png) |
| お礼 | 傾き始め、途中、最深部、起き上がり | 股関節・上半身・頭、両足接地 | [前](preview/bow-before.png) · [後](preview/bow-after.png) · [輪郭](preview/bow-outline.png) |
| 重心移動 | 左へ移り始め、画面左に乗る、中央を通る、画面右に乗る | 股関節・ひざ、両足接地 | [前](preview/shift-before.png) · [後](preview/shift-after.png) · [輪郭](preview/shift-outline.png) |

## モデルと検証

PSDは上腕袖・前腕袖・袖口・手を左右別に分け、髪、襟、顔、胴を分割しています。関節と髪に隠れるブラウスの下塗りはPSDの別レイヤーです。CMO3では分割境界に元絵の画素を重ね、肩・ひじ・手首の位置をガイドに姿勢間のメッシュを補間しています。待機と同じ絵になる地点を通ってから姿勢パラメーターを0に戻します。

ZIPを展開して `nagi-fullbody-new-art-v1` を `Live2DModels` に入れます。ホットキー1〜4が順に「あいさつ」「説明」「お礼」「左右の重心移動」です。各ホットキーは姿勢パラメーターを操作し、顔・口の入力はモーション中も受ける設定です。

| パラメーター | 既定値 | 設定範囲と確認内容 |
| --- | ---: | --- |
| `ParamNagiArtPose` | 0 | 0～20。4つの動作をホットキーで再生 |
| `ParamAngleX/Y/Z` | 0 | −30～+30。VTube Studioの設定はXが±8、Y・Zが±7 |
| `ParamEyeLOpen` / `ParamEyeROpen` | 1 | 0～1。0.5に半目の形を設定 |
| `ParamEyeBallX/Y`、`ParamBrowLY/RY` | 0 | −1～+1 |
| `ParamMouthOpenY` / `ParamMouthForm` | 0 | 開閉0～1、口形−1～+1。笑顔入力は口形0～0.85に割り当て |
| `ParamBreath` | 0 | 0～1。上半身の小さな伸縮 |
| `ParamBodyAngleX/Y/Z` | 0 | −30～+30。CMO3とランタイムでの手動操作用 |

比較動画はv17と新規版を同一画角・同じ収録音声で並べています。v17側の重心移動区間は待機を比較基準にしています。最初の3動作で既存の波音リツ音声と発音時刻を再利用し、リップシンクをオフラインで確認しました。重心移動は無音です。Cubism Coreで正面と角度X ±8°の開眼・半目・閉眼・片目、視線、口の反応を描画しました。Windows版VTube Studio 1.35.10では、APIでホットキー1〜4を呼び出し、顔・まばたき・視線・口の模擬入力を重ね、4動作とも姿勢パラメーターが0へ戻ることを確認しました。[比較の時刻](preview/comparison-timeline.json) · [Coreの確認記録](preview/core-verification.json) · [Windows版VTube Studio APIの確認記録](preview/windows-vts-api.json)

Mac版VTube Studio、実カメラ・実マイク、物理キーボードは未確認です。全身原画をまたぐ中間で、姿勢によって右手・袖口や裾線が一瞬重なる箇所があります。顔向きと視線は正面周辺の試作変形です。採用済み表情の全種の再現、横に大きく向いた顔、虹彩の厳密な輪郭比較、実入力での復帰は開発項目です。

## 再生成

`input/` は生成直後の待機原画1枚と4種類の全身原画シート、登録情報、関節の手動ガイドです。正面の設定画を参照して待機原画を生成し、待機原画を見ながら各動作の全身ポーズを新規に描きました。原画の登録・分割・モデル作成は保存した入力から再生成できます。

WindowsのCubism Editor 5.3、JDK 17以降、Python 3を用意し、Pythonに `numpy`、`Pillow`、`opencv-python-headless`、`psd-tools` を入れます。`source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javacのパス>` を実行してください。Cubism Core確認には `source/check_core.py`、ナレーション付き比較には既存v17の収録済みクリップと発音時刻、FFmpeg、`source/preview_runtime.py` を使います。API確認は `websocket-client` と、ローカルのVTube Studio APIで許可済みの接続を使います。

工程は[三輪くるみ 原画修正版v1](https://github.com/tyamada/kurumi-live2d/tree/main/development/art-revision-v1)を参照しました。キャラクター・映像は こまいろ日和 / Komairo Hiyori、CC BY 4.0。音声は VOICEVOX:波音リツ。[利用条件と音声の規約](../../LICENSE.md)

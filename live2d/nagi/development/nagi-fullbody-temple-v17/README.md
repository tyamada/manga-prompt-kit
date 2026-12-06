# 瀬尾凪 全身トラッキング v17（開発版）

[修正前後の比較画像](v17-temple-comparison.png) · [顔の向き・まばたき・おじぎの比較動画](nagi-v16-v17-temple-comparison.mp4) · [編集用CMO3](nagi-fullbody-temple-v17.cmo3) · [VTube Studio用 SDK 5.0 ZIP](nagi-v17-fullbody-vtube-studio-sdk50.zip) · [runtimeの入口](runtime/nagi-v17-fullbody/nagi-v17-fullbody.model3.json)

[全身v16](../nagi-fullbody-transitions-v16/)では、画面左のこめかみで耳の上に短い肌色の線が見えていました。パーツを一つずつ非表示にして比較し、補足の毛束よりも耳の下地（キャラクターの右耳）の上端が原因と分かりました。髪の下に入る上端だけをなだらかに透過させ、耳の輪郭と位置、前髪・まぶたの描画順は保ちました。

通常のv17は、カメラの口の開きに連動します。マイク音量だけで口の動きを確認する場合は、[マイク確認用モデル](../nagi-v17-mic-check/)を使用します。[GitHub Pagesのv17案内](https://tyamada.github.io/manga-prompt-kit/#nagi-fullbody-temple-v17)

## 動作紹介動画

波音リツの音声付き紹介動画は約19秒です。[YouTubeで視聴](https://www.youtube.com/watch?v=HYbDvDUssds) · [MP4を開く](nagi-v17-introduction-ritsu.mp4)

全身と上半身の拡大を並べ、最後は顔の向き、視線、まばたきを拡大して紹介します。公開版v17のモーションを使い、新規ナレーションに合わせて口形を付けました。

| 時刻 | 内容 |
| --- | --- |
| 0:00 | 自己紹介 |
| 0:02 | あいさつ |
| 0:06 | 説明 |
| 0:10 | お礼 |
| 0:14 | 顔の向き・視線・まばたき |

動画音声は **VOICEVOX:波音リツ** です。[VOICEVOX](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/)

## 確認結果

- 静止画は上段がv16、下段がv17です。左の2列は顔角度Xが−8°と+8°の開眼、右の2列は同じ角度に傾き・おじぎ・片目閉じを重ねた状態です。正面と両目閉じも確認しました。
- 比較動画は左がv16、右がv17です。顔角度Xを±8°まで連続して動かし、半目を通るまばたき、視線、口の開閉、おじぎと呼吸を重ねました。Cubism Coreで比較した全181フレームで、描画差は画面左の耳の上部に限られました。各フレームの差分は[検証CSV](v17-ear-render-verification.csv)に収録しています。
- Steam版 VTube Studio 1.35.10 でSDK 5.0版を読み込み、APIの模擬入力で3動作の切り替えと単独再生を再確認しました。モーションと描画用の形状データはv16と同じです。[確認記録](v17-vts-verification.json)

実カメラ・マイク・物理キーボードでの操作は未確認です。

瀬尾凪／こまいろ日和。[利用条件](../../LICENSE.md)

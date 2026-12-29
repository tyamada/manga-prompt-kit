# 瀬尾凪｜Live2D口パク・まばたき試作

> 瀬尾凪のLive2Dは[専用リポジトリ](https://github.com/tyamada/nagi-live2d)へ移行しました。[動作紹介](https://tyamada.github.io/nagi-live2d/)と[全版索引](https://tyamada.github.io/nagi-live2d/catalog.html)をご利用ください。以下は旧版の記録です。

## 3Dボーンv2（開発版）

YouTube（各36.6秒、VOICEVOX：波音リツ） · [全身モーション紹介](https://www.youtube.com/watch?v=VTFXIWti9cU) · [3Dボーン・パーツ分割・完成表示の比較](https://www.youtube.com/watch?v=XgNwtm3Doa4)

『ためし部』瀬尾凪の冬の室内制服モデルです。正面全身の原画、分割PSD、編集用CMO3、Cubism Viewerで再生できる口リグ試作を収録しています。

[制作チャットに送ったLive2D依頼の原文（Qiita「マンガ制作シリーズ」第12回の参照資料）](handoff-prompts.md)

## 顔角度 XYZ v3 の音声付き通し再生

[波音リツの音声付き動画](development/nagi-head-angle-v3-audio-preview/nagi-head-angle-v3-ritsu-preview.mp4)に、左右端で傾けたときの襟元の拡大を並べています。[確認箇所と時刻](development/nagi-head-angle-v3-audio-preview/)

## 新規正面モデルの顔角度 XYZ v3

左右端に傾きを重ねたときに見えていた襟の付け根の色差を整え、Viewerで表情と口パクを合わせて確認しました。[編集用CMO3・Viewer用モデル・再生手順](development/nagi-new-front-head-angle-v3/)

## 新規正面モデルの顔角度 XYZ v2

左右端に傾きを重ねたときに髪と襟の間に出ていた細線を修正し、Viewerで表情と口パクを合わせて確認しました。[編集用CMO3・Viewer用モデル・再生手順](development/nagi-new-front-head-angle-v2/)

## 新規正面モデルの顔角度 XYZ v1

設定画 v2 の左右斜めを基に顔の輪郭、奥の目と耳、前髪と首に変形キーを設定し、Cubism Viewerで表情・口パクとの組み合わせを確認しました。[編集用CMO3・Viewer用モデル・再生手順](development/nagi-new-front-head-angle-v1/)

## 新規正面モデルの目・眉リグ v2

眉を大きく動かしたときに前髪と肌に残っていた線を修正し、まばたき・視線・眉・口パクを Cubism Viewer で同時に確認しました。[編集用CMO3・Viewer用モデル・再生手順](development/nagi-new-front-eye-brow-v2/)

## 新規正面モデルの目・眉リグ v1

左右別々のまばたき、視線、眉の上下と傾きを追加し、口パク v5 と重ねて Cubism Viewer で確認しました。[編集用CMO3・Viewer用モデル・再生手順](development/nagi-new-front-eye-brow-v1/)

## 口パク v4・v5 の音声付き比較

[調整4箇所の比較動画](development/nagi-new-front-ritsu-comparison-v1/)で、同じ音声に合わせた左右の口形を通常速度と0.5倍速で確認できます。

## 新規正面モデルの波音リツ口パク v5

波形とスペクトルを短い区間ごとに確認し、促音後の開き3箇所と「き→お」の口幅を調整しました。[音声付き通し再生動画](development/nagi-new-front-ritsu-lipsync-v5/nagi-ritsu-v5-preview.mp4) · [Viewer用モデルと照合記録](development/nagi-new-front-ritsu-lipsync-v5/)

## 新規正面モデルの音声付き通し再生

[口パク v4 の通し再生動画](development/nagi-new-front-ritsu-preview-v1/nagi-ritsu-v4-preview.mp4)で、波音リツの音声と口形を一緒に確認できます。[動画と使用モデルの詳細](development/nagi-new-front-ritsu-preview-v1/)

## 新規正面モデルの波音リツ口パク v4

隣り合う母音6箇所で口幅と開きの切り替えを調整しました。[Viewer用モデル・モーション・再生手順](development/nagi-new-front-ritsu-lipsync-v4/)

## 新規正面モデルの波音リツ口パク v3

マ行・バ行の閉口前後と、静かな促音の口形を調整しました。[Viewer用モデル・モーション・再生手順](development/nagi-new-front-ritsu-lipsync-v3/)

## 新規正面モデルの波音リツ口パク v2

アクセント試聴版3の波形に合わせて、休止と語尾で閉じ口に戻るタイミングを調整しました。[Viewer用モデル・モーション・再生手順](development/nagi-new-front-ritsu-lipsync-v2/)

## 新規正面モデルの波音リツ口パク v1

口リグ v2 にアクセント試聴版3の口パクを合わせ、Cubism Viewerで再生を確認しました。[Viewer用モデル・モーション・再生手順](development/nagi-new-front-ritsu-lipsync-v1/)

## 新規正面モデルの口リグ v2

半開きの口内が淡く見える補間を調整し、Cubism Editorで開閉と口幅の組み合わせを確認しました。[編集用CMO3と確認内容](development/nagi-new-front-mouth-rig-v2/)

## 新規正面モデルの口リグ v1

開閉と口幅のキーを設定し、Cubism Editorで組み合わせを確認しました。[編集用CMO3と確認内容](development/nagi-new-front-mouth-rig-v1/)

## 正面原画の口パク用パーツ分け v1

閉口線・開口輪郭・口内・舌を分け、Cubism Editorで重なりを確認しました。[修正版PSD・確認用CMO3](development/nagi-new-front-mouth-parts-v1/)

## 正面原画の下地修正版 v5

口を隠したときに見える下地を、周囲の肌色に合わせました。[修正版PSD・確認用CMO3](development/nagi-new-front-underpaint-v5/)

## 正面原画の下地修正版 v4

左右の目の縁と下地の肌色を、周囲の肌に合わせました。[修正版PSD・確認用CMO3](development/nagi-new-front-underpaint-v4/)

## 正面原画の下地修正版 v3

前髪を隠したときの額とこめかみの線を除き、肌色をつなげました。[修正版PSD・確認用CMO3](development/nagi-new-front-underpaint-v3/)

## 正面原画 v2 の下地追加版

額・こめかみと左右の目・口の下地を描き足し、Cubism Editorで表示切り替えを確認しました。[下地追加PSD・確認用CMO3](development/nagi-new-front-underpaint-v2/)

## 新規Live2D用 正面原画 v2

設定画 v2 の中央を透過原画と10レイヤーのPSDにしました。Cubism Editorで正面の重なりを確認済みです。[原画・PSD](development/nagi-new-front-v2/)

## 新規Live2D用設定画 v2

新しい制作の出発点として、胸上の正面と左右斜めを描き起こしました。[設定画 v2](development/nagi-setting-art-v2/)

## 新規Live2D用 正面原画 v1

設定画を基に胸上の正面原画を作り、10レイヤーのPSDに分けました。[原画・PSD・確認結果](development/nagi-new-front-v1/)

## 新規Live2D用設定画

胸上の正面・左右斜めを並べた[瀬尾凪の設定画](development/nagi-setting-art-v1/)を掲載しました。

## 顔角度XYZ v36（あいさつの途中姿勢・開発版）

右腕を上げ下げする途中の袖の厚みと袖口を立ち絵に合わせ、下ろすときの手首の返しを調整しました。[v36のモデルと修正前後の比較](development/nagi-angle-xyz-v36/)に、「説明」と「お礼」の実機確認と、波音リツの音声付きの組み合わせ確認を追記しました。
APIで顔・視線・口などの入力を送りながら、3種類の手の演技と「あいさつ」から「説明」への切り替えも確認しました。[検証結果](development/nagi-angle-xyz-v36/README.md#vtube-studioのapi入力での確認)
[「説明」の全身立ち絵](development/nagi-angle-xyz-v36/nagi-v36-present-pose-art.png)は、右手を差し出す姿勢の作画資料です。
[袖口に見える肌色の帯の調査](development/nagi-angle-xyz-v36/README.md#袖口に見える肌色の帯)を追記しました。

## 顔角度XYZ v37（左右の袖口・開発版）

手首の肌色が左右の袖口にかからないよう描画順を調整しました。[モデルと確認結果](development/nagi-angle-xyz-v37/)に、VTube Studioでの待機姿勢と「説明」の確認画像、修正前後の全身比較、立ち絵との手の位置の比較を収録しています。

## 顔角度XYZ v38（「説明」の右手・開発版）

「説明」で差し出す右手を立ち絵に近づけました。[モデルと確認結果](development/nagi-angle-xyz-v38/)にVTube Studioでの確認画像、v37との比較動画、立ち絵との比較を掲載しています。

## 顔角度XYZ v39（「説明」の手首・開発版）

右手を差し出したときの指先の向きと、腕を下ろすときの手首の戻りを調整しました。[VTube Studio用モデルと比較](development/nagi-angle-xyz-v39/)に確認画像と0.4倍速の動画を収録しています。[波音リツの音声付き通し再生](development/nagi-angle-xyz-v39/nagi-v39-ritsu-gestures-combined.mp4)では、口パク・まばたき・視線・呼吸を身振りと一緒に確認できます。

## 顔角度XYZ v40（「お礼」の髪と袖・開発版）

頭を傾けたときに画面左の髪と袖の間に出る細い線を、毛先の動きを調整して修正しました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v40/)に音声付き通し比較と拡大画像を収録しています。

## 顔角度XYZ v41（「お礼」の袖の輪郭・開発版）

画面左の袖の外縁を描き直しました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v41/)に「お礼」の音声付き比較と拡大画像を収録しています。

## 全身ポーズ資料 v1

[あいさつ・説明・お礼の全身立ち絵](development/nagi-joint-pose-art-v1/)を追加しました。各動作の途中と決め姿勢を、肘の曲げ方、前腕の回転、骨盤と足裏の支えが見える画角で描いています。

## 顔角度XYZ v42（肩・肘・手首とお礼の前傾・開発版）

全身立ち絵を基に、「あいさつ」「説明」での右腕の関節の動きと、「お礼」での股関節からの前傾を調整しました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v42/)に実機画像とv41との音声付き比較を収録しています。

## 顔角度XYZ v43（「お礼」のあごと髪・開発版）

前傾に合わせて、あごと毛先が遅れて動くようにしました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v43/)にv42と同じ画角での音声付き比較を収録しています。

## 顔角度XYZ v44（「あいさつ」の前腕の軌道・開発版）

右前腕の上げ下ろしを調整し、途中で右手が胴体に近い位置を通るようにしました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v44/)にv43との音声付き比較を収録しています。

## 顔角度XYZ v45（「説明」の手のひら・開発版）

右手のひらの見かけの幅と指先の向きを調整しました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v45/)にv44との音声付き比較を収録しています。

## 顔角度XYZ v46（「説明」の前腕と毛先・開発版）

手を差し出したとき、細い線としてのぞいていた毛先を袖の裏に収めました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v46/)にv45との音声付き比較を収録しています。

[波音リツの音声付き通し再生](development/nagi-angle-xyz-v46/nagi-v46-ritsu-gestures-combined.mp4)では、3つの身振りに口パク・視線・まばたき・呼吸を重ねたときの全身と右腕を確認できます。

[VTube Studio APIでの追従確認](development/nagi-angle-xyz-v46/#vtube-studio-apiでの追従確認)では、単独再生と再生中の切り替えで顔・視線・口の入力への反応を検証しました。

## 新規全身原画 v1（開発版）

待機と4動作を新たに描き起こしました。[原画・PSD・確認記録](development/nagi-fullbody-new-art-v1/) · [VTube Studio用ZIP](development/nagi-fullbody-new-art-v1/artifacts/nagi-fullbody-new-art-v1-vts-sdk50.zip) · [v17との音声付き比較](development/nagi-fullbody-new-art-v1/preview/v17-v1-motion-comparison.mp4)

## 全身トラッキング v17

- **全身トラッキング版**　カメラの顔と口の動きを使う設定です。[VTube Studio用ZIP](development/nagi-fullbody-temple-v17/nagi-v17-fullbody-vtube-studio-sdk50.zip) · [編集データ・こめかみと耳の比較](development/nagi-fullbody-temple-v17/)
- **動作紹介**　「あいさつ」「説明」「お礼」と顔の動きを、波音リツのナレーション付きで紹介します。[公開動画（18.6秒）](https://tyamada.github.io/manga-prompt-kit/#nagi-v17-introduction) · [YouTubeで視聴](https://www.youtube.com/watch?v=HYbDvDUssds)
- **マイク確認用**　マイク音量を口の開閉に割り当てた別モデルです。[VTube Studio用ZIP](development/nagi-v17-mic-check/nagi-v17-mic-check-vtube-studio-sdk50.zip) · [設定・導入手順](development/nagi-v17-mic-check/)

Steam版VTube Studioで両モデルの読み込みを確認済みです。全身トラッキング版ではAPIの模擬入力と3動作を確認しました。実カメラによる追従、実マイクでの発声への反応、物理キーボードでの操作は未確認です。

## 全身トラッキング v16

「説明」から「あいさつ」に切り替えるときの腕の落ち込みを調整しました。[比較動画と確認結果](development/nagi-fullbody-transitions-v16/) · [VTube Studio用 SDK 5.0 ZIP](development/nagi-fullbody-transitions-v16/nagi-v16-fullbody-vtube-studio-sdk50.zip)

## 全身トラッキング v15

「あいさつ」から「説明」に切り替えるときの腕の落ち込みを調整しました。[比較動画と確認結果](development/nagi-fullbody-transitions-v15/) · [VTube Studio用 SDK 5.0 ZIP](development/nagi-fullbody-transitions-v15/nagi-v15-fullbody-vtube-studio-sdk50.zip)

## 全身トラッキング v14

全身3動作に顔角度XYZ、左右のまばたきと眉、視線、口パク、胸元の呼吸を追加しました。[編集ファイルと確認結果](development/nagi-fullbody-tracking-v14/) · [波音リツの音声付き通し再生](development/nagi-fullbody-tracking-v14/nagi-v14-ritsu-integrated.mp4) · [VTube Studio用 SDK 5.0 ZIP](development/nagi-fullbody-tracking-v14/nagi-v14-fullbody-vtube-studio-sdk50.zip)

## 全身3動作の通し確認 v13

後ろ髪のパラメータをアートメッシュと親デフォーマに分け、Cubism Editor FREE版での読み込み通知を解消しました。[編集ファイル・3動作の通し動画](development/nagi-fullbody-gestures-v13/)を収録しています。

## 「お礼」の毛束の縁 v12

頬横の毛束の縁に残っていた小さな明るい点を補修しました。[編集用ファイル・通し比較・3姿勢の拡大](development/nagi-fullbody-thanks-v12/)を確認できます。

## 「お礼」の頬横の髪 v11

頬横の毛束の境目に重なりを足し、おじぎの途中で見えていた斜めの跡を修正しました。[編集用ファイル・通し比較・3姿勢の拡大](development/nagi-fullbody-thanks-v11/)を公開用にまとめています。

## 「お礼」の後ろ髪 v10

首の高さで後ろ髪を横切る細い境目に、元の髪色で重なりを足しました。[編集用ファイル・通し比較・3姿勢の拡大](development/nagi-fullbody-thanks-v10/)を確認できます。

## 「お礼」モーション v9

頭を先に下げ、肩と胸元が続いて動く軽いおじぎを追加しました。[編集用ファイルと通し再生](development/nagi-fullbody-thanks-v9/)で、髪と肩・袖の重なりを確認できます。

## 「あいさつ」モーション v8

肩・ひじ・手首の順に腕を上げ、右手を軽く2回振って待機姿勢へ戻ります。[編集用ファイルと通し再生](development/nagi-fullbody-greeting-v8/)

## 「説明」の右ひじ下の毛先 v7

腕を差し出したときに右ひじの下に見えていた後ろ髪の毛先を、袖の裏へ収めました。[編集用ファイルと比較動画](development/nagi-fullbody-present-hair-v7/)

## 「説明」モーション v6

肩・ひじ・手首に続けて右手のひらを返すシーンを追加し、Cubism Editorで待機姿勢へ戻るまで確認しました。[編集用ファイル・通し再生](development/nagi-fullbody-present-v6/)

## 「説明」の右手のひら返し v5

手のひらを返す途中の右手の作画と変形キーを追加し、袖口とのつながりをCubism Editorで確認しました。[編集用CMO3・途中の作画・確認画像](development/nagi-fullbody-palm-turn-v5/)

## 左袖と毛先の重なり v4

左ひじを深く曲げるとき、後ろ髪の毛先が袖の裏に収まるように調整しました。[編集用CMO3・v3とv4の比較](development/nagi-fullbody-sleeve-hair-v4/)

## ひじの袖変形 v3

左右の上腕袖と前腕袖にワープを加え、深く曲げたときの折れと外側の角をなだらかにしました。[編集用CMO3・角度ごとの比較](development/nagi-fullbody-sleeve-warp-v3/)

## 全身の下地と腕の回転 v2

肩・ひじ・手首と髪の下の胴体を描き足し、Cubism Editorで左右の腕を回転させてつながりを確認しました。[編集用PSD・CMO3・曲げ姿勢の確認画像](development/nagi-fullbody-underpaint-rig-v2/)

## 全身立ち絵のパーツ切り出し v1

待機姿勢の全身と、「あいさつ」「説明」の右腕をレイヤーに分けました。[編集用PSD・透明PNG・関節軸の候補座標](development/nagi-fullbody-cutouts-v1/)

## 顔角度XYZ v56（全身立ち絵60枚を基にした3動作・開発版）

「あいさつ」「説明」「お礼」の60時刻について、関節の値を指定した全身イラストを先に作り、右腕と袖の変形を調整しました。[全身立ち絵と測定表](development/nagi-angle-xyz-v56/) · [VTube Studioでの60姿勢の比較](development/nagi-angle-xyz-v56/vtube-studio-check/)

## 顔角度XYZ v55（全身立ち絵を基にした3動作・開発版）

「あいさつ」「説明」「お礼」の反映前の全身立ち絵60枚を作り、指定した関節位置を右腕の変形に反映しました。[立ち絵、座標表、音声付き比較](development/nagi-angle-xyz-v55/)

## 顔角度XYZ v54（3動作の関節と全身作画資料・開発版）

「あいさつ」「説明」「お礼」の0.1秒ごとの関節測定と全身ポーズを基に、右腕と袖を調整しました。[全身ポーズ60枚、測定表、音声付き比較](development/nagi-angle-xyz-v54/)

## 「あいさつ」の全身立ち絵

[v53の0.80秒・0.90秒を参照した全身立ち絵](development/nagi-wave-joint-art-v1/)で、肩・肘・手首と袖のつながりを比較できます。

## 顔角度XYZ v53（「あいさつ」の上腕側の袖・開発版）

「あいさつ」の肘のすぐ上で、上腕側の袖の曲がりを周囲の三角形に分散しました。[VTube Studio用モデルとv52との音声付き比較](development/nagi-angle-xyz-v53/)

## 顔角度XYZ v52（「あいさつ」の前腕側の袖・開発版）

「あいさつ」で肘のすぐ袖口側に集中していた袖の曲がりを周囲の三角形に分散しました。[VTube Studio用モデルとv51との音声付き比較](development/nagi-angle-xyz-v52/)

## 顔角度XYZ v51（「あいさつ」の肘と袖・開発版）

「あいさつ」で肘の位置を固定して袖の折れを整え、上げ切り用の袖の重なりを取り除きました。[VTube Studio用モデルとv50との音声付き比較](development/nagi-angle-xyz-v51/)

## 顔角度XYZ v50（「あいさつ」の肘の曲げ方・開発版）

「あいさつ」の上げ下ろしで肘の角度変化を緩やかにし、袖の曲げを肘の周囲に分散させました。[VTube Studio用モデルとv49との音声付き比較](development/nagi-angle-xyz-v50/)

## 顔角度XYZ v49（「あいさつ」の前腕と袖口・開発版）

「あいさつ」で前腕の縮みを抑え、袖の先端を袖口・手と同じ変形に合わせました。[VTube Studio用モデルとv48との音声付き比較](development/nagi-angle-xyz-v49/)

## 顔角度XYZ v48（「あいさつ」の手と袖・開発版）

「あいさつ」で手と袖の切り替えを揃え、前腕の縮みと曲がり方を調整しました。[VTube Studio用モデルとv47との音声付き比較](development/nagi-angle-xyz-v48/)に、腕を上げて戻す全区間を収録しています。

## 顔角度XYZ v47（「あいさつ」の肘と毛先・開発版）

「あいさつ」で右肘の下にのぞく毛先を、上げ下ろしの途中で袖の裏に収めました。[VTube Studio用モデルと確認結果](development/nagi-angle-xyz-v47/)にv46との音声付き比較を収録しています。

## 顔角度XYZ v35（あいさつの毛先と手首・開発版）

肘の外へ出ていた毛先を袖の裏へ収め、あいさつの手首の返しと戻りを調整しました。[v35のモデル・実機画像・低速比較動画](development/nagi-angle-xyz-v35/)を掲載しています。

## 顔角度XYZ v34（右手のあいさつ修正版・開発版）

途中姿勢の右肘と手首を体側へ寄せ、袖を横切っていた横髪を袖の後ろに配置しました。[v34のモデル・原画との比較・実機確認](development/nagi-angle-xyz-v34/)に、SDK 5.0試作ZIPと波音リツの音声付き比較動画を収録しています。

## 顔角度XYZ v33（右手のあいさつ・開発版）

手を上げる途中と、上げ切った姿勢の立ち絵を基に、肘・前腕・袖口の変形と、手のひらを返す動きを追加しました。[立ち絵と試作モデル・比較動画](development/nagi-angle-xyz-v33/)

## 顔角度XYZ v32（立ち姿と手の演技）

足元を保つ小さな重心移動と、VTube Studioのホットキーで呼び出せる右手の演技を追加しました。[SDK 5.0モデルZIP](development/nagi-angle-xyz-v32/nagi-v32-vtube-studio-sdk50.zip) · [映像と検証記録](development/nagi-angle-xyz-v32/)

## 顔角度XYZ v31（VTube Studio追従調整）

眉の左右独立と、胸元の小さな胴体X・Yの動きをVTube StudioのAPIとCubism Coreで確認しました。[VTube Studio用モデルZIP](development/nagi-angle-xyz-v31/nagi-v31-vtube-studio-sdk50.zip) · [導入手順と検証記録](development/nagi-angle-xyz-v31/)

## 顔角度XYZ v30

自己紹介にかけて口角が上がり、目元が遅れてやわらぐモーションを追加しました。[VTube Studio用モデルZIP](development/nagi-angle-xyz-v30/nagi-v30-vtube-studio-sdk50.zip) · [波音リツの音声付き比較・VTube Studioでの確認結果](development/nagi-angle-xyz-v30/)

## 顔角度XYZ v29

半開口と全開口で口角が微笑みに追随するよう調整しました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v29/)

[VTube Studio SDK 5.0版のAPI追従試験・比較動画・測定CSV](development/nagi-angle-xyz-v29/#vtube-studio-apiでの追従試験)を追加しました。

## 顔角度XYZ v28

冒頭で顔を向けたときに画面左の髪の外縁に出る段差を調整しました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v28/)

## 顔角度XYZ v27

深く傾けたときに髪と肩の境目に出る細い線を補足作画で整えました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v27/)

## 顔角度XYZ v26

頭を傾けたときに目より下の髪が追随するようにし、肩付近での毛束の動きを抑えました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v26/)

## 顔角度XYZ v25

顔を振ったとき、首の下地と影が顎について横へ動く問題を修正しました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v25/)

## 顔角度XYZ v24

耳を固定したまま、耳を覆う毛束と横髪の継ぎ目を整えました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v24/)

## 顔角度XYZ v23

耳を頭に対して固定し、横髪が奥側の耳を少しずつ覆うよう調整しました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v23/)

## 顔角度XYZ v22

横を向く途中の耳と横髪の重なりを調整しました。[モデル・拡大比較・音声付き動画](development/nagi-angle-xyz-v22/)

## 顔角度XYZ v21

横向きの顔と髪の幅を整え、顎から上の独立した回転を引き継ぎました。[モデルと音声付き比較](development/nagi-angle-xyz-v21/)

## 顔角度XYZ v20

首と襟を安定させ、顎を含む頭の回転を胴体から分けた試作です。[モデルと音声付き比較](development/nagi-angle-xyz-v20/)

## 顔角度XYZ v19

＋30°に傾きを重ねたときに顎脇へ出る肌色の縁を補足下地の修正で解消しました。[モデル・顎脇の拡大比較・音声付き動画](development/nagi-angle-xyz-v19/)

## 顔角度XYZ v18

左右の可動端で横髪の外縁と顎から首の段差を調整しました。[モデル・比較画像・音声付き比較動画](development/nagi-angle-xyz-v18/)

## 顔角度XYZ v17

紹介ショート用に左右の眉と笑い目、閉口の微笑み、上半身の傾きと遅れて動く前髪・横髪を追加しました。[モデル・比較試写・確認範囲](development/nagi-angle-xyz-v17/)

## 顔角度XYZ v16

肩と胸の広がり、リボンの上下が見えるように呼吸リグを調整しました。[モデルと再生手順](development/nagi-angle-xyz-v16/)

## 顔角度XYZ v15

胸元とリボンの変形を呼吸パラメータに割り当て、既存モーションに呼吸を追加しました。[モデルと呼吸モーション](development/nagi-angle-xyz-v15/)

## 顔角度XYZ v14

角度X 0〜＋11を中心に画面右の横髪と耳の上の重なりを調整しました。[ショート用モデル・比較画像・Viewerでの確認結果](development/nagi-angle-xyz-v14/)

## 顔角度XYZ v13

v12のまばたきで毛先が肌色に覆われる問題を修正し、白目と虹彩を左右それぞれの開口に合わせました。[ショート用モデル・正面と両斜めの比較画像](development/nagi-angle-xyz-v13/)

## 顔角度XYZ v12

右端のこめかみのつなぎ目を調整しました。[波音リツの音声付き通し再生動画](development/nagi-angle-xyz-v12/nagi-v12-preview.mp4)も収録しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v12/)

## 顔角度XYZ v11

右端のこめかみのつなぎ目を調整しました。[波音リツの音声付き通し再生動画](development/nagi-angle-xyz-v11/nagi-v11-preview.mp4)も収録しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v11/)

## 顔角度XYZ v10

右端のこめかみのつなぎ目を調整しました。[波音リツの音声付き通し再生動画](development/nagi-angle-xyz-v10/nagi-v10-preview.mp4)も収録しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v10/)

## 顔角度XYZ v9

右端のこめかみのつなぎ目を調整しました。[波音リツの音声付き通し再生動画](development/nagi-angle-xyz-v9/nagi-v9-preview.mp4)も収録しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v9/)

## 顔角度XYZ v8

右端のこめかみ付近のハイライトを調整し、視線・まばたき・口パクを含む通し再生を確認しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v8/)

[v8の音声付き通し再生動画](development/nagi-angle-xyz-v8/nagi-v8-preview.mp4)で左右端の髪、視線・まばたき・口パクを確認できます。

## 顔角度XYZ v7

左右端で後ろ髪の外縁を調整し、視線・まばたき・口パクを含む通し再生を確認しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v7/)

## 顔角度XYZ v6

左右端で奥側の髪と耳の継ぎ目を調整し、視線・まばたき・口パクを含む通し再生を確認しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v6/)

## 顔角度XYZ v5

横髪と耳の重なりを角度ごとに調整し、左右端で奥側の耳に重なる補足作画を加え、Cubism Viewerで視線・まばたき・口パクを含む通し再生を確認しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v5/)

## 顔角度XYZ v4

左右端で髪の外縁と耳の下地を調整しました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v4/)

## 顔角度XYZ v3

境界と首の下地を調整し、左右端の顎の二重線を修正しました。後ろ髪の上端と額の下地も調整し、前髪・耳付近の継ぎ目を目立ちにくくしました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v3/)

## 顔角度XYZ v2

左右斜めの参考画に合わせて頬から顎の輪郭を変形し、奥側の目の横幅を狭めました。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v2/)

## 顔角度XYZ試作 v1

補足作画を入れたモデルに、顔を小さく動かすXYZキーを設定しました。Cubism Viewerで視線・まばたき・口パクとの組み合わせを確認できます。[編集用モデル・Viewer用モデル・再生手順](development/nagi-angle-xyz-v1/)

## 正面PSDの補足作画レイヤー v1

額・左右の耳・首を分け、正面PSDに位置と色を合わせました。[PSDとCubism Editor確認用CMO3](development/head-underpaint-v1/)

## 顔角度用の参考画と補足作画 v1

左右斜めの参考画、額・耳・首の補足作画、透過の肌パーツ素材を追加しました。[作画資料と使用メモ](development/head-turn-art-v1/)

## アクセント試聴版3の全フレーズ確認版

[Viewer用モデル一式](development/front-separation/nagi-narration-v2-accent-v3-full-sync/runtime/) · [発音境界の比較CSV](development/front-separation/nagi-narration-v2-accent-v3-full-sync/phoneme-boundaries.csv)

[音声付き通し再生動画](development/front-separation/nagi-narration-v2-accent-v3-full-sync/nagi-full-phrases-preview.mp4)は13.5秒です。Cubism Viewerのモデル表示を収録し、口の動きとモーションの時刻を照合して、試聴版3の音声を合わせました。音声は **VOICEVOX:波音リツ** です。音声には[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

先に調整した2フレーズに加え、残りを5区間に分けて確認しました。「引っかかった」の促音から後続子音までの閉口、無声母音での口幅、連続する母音の口幅の切り替えを調整しています。Cubism Viewerで `nagi-narration-v2-accent-v3-full-sync.model3.json` を開いて、`Narration` を再生してください。音声は下記のアクセント試聴版3の手順で用意できます。

## アクセント試聴版3の口パク微調整

[Viewer用モデル一式](development/front-separation/nagi-narration-v2-accent-v3-detail/runtime/) · [発音境界の比較CSV](development/front-separation/nagi-narration-v2-accent-v3-detail/phoneme-boundaries.csv)

「せおなぎです」と「うまくいったところも」の口幅の切り替えと閉口を調整しました。Cubism Viewerで `nagi-narration-v2-accent-v3-detail.model3.json` を開き、`Narration` を選びます。音声を合わせる場合は下記のアクセント試聴版3の手順を使ってください。

## ナレーションv2のアクセント試聴版3

[Viewer用モデル一式](development/front-separation/nagi-narration-v2-accent-v3/runtime/) · [試聴版3の合成クエリ](development/front-separation/nagi-narration-v2-accent-v3/narration-v2-accent-preview-3-query.json) · [発音境界のCSV](development/front-separation/nagi-narration-v2-accent-v3/phoneme-boundaries.csv)

「せ↗お、な↘ぎです」「うま↘く、いっ↗たところ↘も」の音声に合わせて、開閉と口幅を調整しました。Cubism Viewerで `nagi-narration-v2-accent-v3.model3.json` を開き、`Narration` で約13秒のモーションを再生できます。音声を合わせる場合は、試聴版3の合成クエリをVOICEVOX:波音リツ（ノーマル、スタイル9）で合成し、生成したWAVをViewerの「音声」欄に指定してください。音声利用時は「VOICEVOX:波音リツ」と表示してください。

## ナレーションv2の口パク調整版

[Viewer用モデル一式](development/front-separation/nagi-narration-v2-sync-v2/runtime/) · [発音境界の比較CSV](development/front-separation/nagi-narration-v2-sync-v2/phoneme-boundaries.csv)

`nagi-narration-v2-sync-v2.model3.json` の `Narration` で約13秒のモーションを再生できます。促音・休止などの境目で閉口するよう調整し、母音が切り替わるときの口幅を合わせました。音声を合わせる場合は、下記のナレーションv2の手順で同じWAVを合成して指定してください。

## 波音リツのナレーション改稿

[原稿](development/voice-audition/narration-v2.txt) · [合成クエリ](development/front-separation/nagi-narration-v2/narration-v2-query.json) · [Viewer用モデル一式](development/front-separation/nagi-narration-v2/runtime/)

Cubism Viewerで別版の `runtime/nagi-gaze-lipsync-v2.model3.json` を開き、`Narration` を再生すると約13秒の口パクを確認できます。音声を合わせる場合は、合成クエリをVOICEVOX:波音リツ（ノーマル、スタイル9）で合成し、生成したWAVをViewerの「音声」欄で指定します。試作時はEngine 0.26.2、Core 0.17.0を使用しました。音声利用時は「VOICEVOX:波音リツ」を表示してください。

## 視線＋まばたき＋口パク v2

[Viewer用モデル一式](development/front-separation/nagi-gaze-lipsync-v2/runtime/) · [編集用CMO3](development/front-separation/nagi-gaze-lipsync-v2/nagi-gaze-lipsync-v2.cmo3) · [虹彩と白目のPSD](development/front-separation/nagi-gaze-lipsync-v2/nagi-gaze-plates.psd)

視線を大きく動かしたときに見える白目の縁に陰影を加えました。Cubism Viewerで `nagi-gaze-lipsync-v2.model3.json` を開き、`GazeCheck` で視線と左右のまばたき、`Ritsu` で12.43秒の口パクを再生できます。音声を追加する場合は下記の口リグv3の手順を参照してください。

## 視線＋まばたき＋口パク v1

[Viewer用モデル一式](development/front-separation/nagi-gaze-lipsync-v1/runtime/) · [編集用CMO3](development/front-separation/nagi-gaze-lipsync-v1/nagi-gaze-lipsync-v1.cmo3) · [虹彩と白目のPSD](development/front-separation/nagi-gaze-lipsync-v1/nagi-gaze-plates.psd)

正面モデルの両目の視線を `ParamEyeBallX` と `ParamEyeBallY` で上下左右に動かせます。`nagi-gaze-lipsync-v1.model3.json` の `GazeCheck` では斜めとまばたきの重なりも確認でき、`Ritsu` では12.43秒の通しモーションを再生できます。音声の追加方法は下記の口リグv3の手順を参照してください。

## 左右独立のまばたき＋口パク v4

[Viewer用モデル一式](development/front-separation/nagi-blink-lipsync-v4/runtime/) · [編集用CMO3](development/front-separation/nagi-blink-lipsync-v4/nagi-blink-lipsync-v4.cmo3)

左右の開閉値0.85で上まぶたの補助レイヤーが完全に透明になるよう調整し、全開に近いときに見えていた縁を抑えました。`nagi-blink-lipsync-v4.model3.json` の `Ritsu` で12.43秒の通しモーション、`IndependenceCheck` で片目ずつと両目の開閉を確認できます。

## 左右独立のまばたき＋口パク v3

[Viewer用モデル一式](development/front-separation/nagi-blink-lipsync-v3/runtime/) · [編集用CMO3](development/front-separation/nagi-blink-lipsync-v3/nagi-blink-lipsync-v3.cmo3)

左右の開閉値0.75にキーを追加し、全開に近いところで上まぶたの線を元のまつげに寄せました。`nagi-blink-lipsync-v3.model3.json` の `Ritsu` で12.43秒の通しモーション、`IndependenceCheck` で左右の開き始め・半閉じ・全閉を確認できます。口パクには元の口リグv3の曲線を使っています。

## 左右独立のまばたき＋口パク v2

[Viewer用モデル一式](development/front-separation/nagi-blink-lipsync-v2/runtime/) · [編集用CMO3](development/front-separation/nagi-blink-lipsync-v2/nagi-blink-lipsync-v2.cmo3)

左右のまぶたに半閉じの形を追加し、閉じ目の目尻が前髪に重なる範囲を調整しました。Cubism Viewerで `nagi-blink-lipsync-v2.model3.json` を開き、`Ritsu` で通しモーション、`IndependenceCheck` で半閉じと片目ずつ・両目の閉じを確認できます。音声を合わせる場合は下記の台詞と合成クエリを使います。

## 左右独立のまばたき＋口パク v1

[Viewer用モデル一式](development/front-separation/nagi-blink-lipsync-v1/runtime/) · [編集用CMO3](development/front-separation/nagi-blink-lipsync-v1/nagi-blink-lipsync-v1.cmo3) · [閉じ目のPSD](development/front-separation/nagi-blink-lipsync-v1/nagi-blink-lids.psd)

Cubism Viewer (for OW) 5.3.05で `nagi-blink-lipsync-v1.model3.json` を開き、`Ritsu` で口パクとまばたきの通しモーションを再生できます。`IndependenceCheck` では本人左目、右目、両目の順に閉じた状態を短く保持するので、発話中の重なりを確認できます。元の口パクv3の2曲線を使用しています。波音リツの音声を合わせる場合は下記の同じ台詞と合成クエリを使い、Viewerで生成したWAVを指定してください。

## 口リグ試作 v3

閉口線・開口輪郭・口内・舌を分け、`ParamMouthOpenY` で口の開閉、`ParamMouthForm` で横幅を制御します。v3では波音リツの合成フレームを元のWAVと照合して、開閉と母音の口幅が切り替わる時刻を調整しました。Cubism Viewer 5.3.05で約12.43秒の通し再生を確認しています。現段階で動作確認した範囲は正面モデルの口です。

| ファイル | 用途 |
|---|---|
| [Viewer用モデル一式](development/front-separation/mouth-rig-v5-ritsu-timing-v3/) | model3.json、MOC3、テクスチャ、v3モーション、発音境界の比較CSV |
| [編集用CMO3](development/front-separation/mouth-rig-v5-prototype/nagi-mouth-rig-v5-prototype.cmo3) | Cubism Editorで口の可動キーを編集 |
| [口リグ用分割PSD v5](development/front-separation/nagi-mouth-rig-source-v5.psd) | 口の4レイヤーと全身素材 |
| [口形の確認動画](development/front-separation/nagi-ritsu-lipsync-preview.mp4) | v3以前の画像合成プレビュー。音声は VOICEVOX:波音リツ |

1. Viewer用モデルのフォルダーを一式取得し、Cubism Viewer (for OW) 5.3.05以降で `nagi-mouth-rig-v5-ritsu-timing-v3.model3.json` を開きます。
2. モーション一覧の `Ritsu` から `nagi-namine-ritsu-vowels-v3` を選び、再生します。配布モデルは無音で再生できます。
3. 音声を合わせる場合は、[台詞](development/voice-audition/script.txt)と[合成クエリ](development/voice-audition/nagi-namine-ritsu-query.json)を使い、VOICEVOX:波音リツ（ノーマル、スタイル9）で合成します。試作時はVOICEVOX Core 0.17.0を使用しました。生成したWAVをViewerのモーション設定の「音声」で指定します。音声利用時は「VOICEVOX:波音リツ」を表示してください。[VOICEVOX 波音リツ](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [音源利用規約](https://www.canon-voice.com/terms/)

[Windows制作と検証の記録](docs/windows-production-start.md)

## 正面全身原画

2026年11月23日制作の原画 v1。

[透過PNGを開く](source/nagi-front-winter-indoor-v1.png)

![瀬尾凪の正面全身原画](source/nagi-front-winter-indoor-v1.png)

- 1024 × 1536 px、RGBA PNG、背景透過。
- 採用プロフィールv1（2026-11-09）の顔立ち、青黒の長い直毛・前髪、169cmの細身の体格を参照。
- 2026-11-18採用の冬の室内制服：白長袖ブラウス、ティールのリボン、紺プリーツスカート・ハイソックス、茶ローファー。
- 正面の自然な立ち姿。両腕は胴から少し離し、両手は空。頭頂から靴底まで収録。
- 背景・文字・床の影・装飾なし。人物の通常の陰影は残しています。

## 全身原画v3 フェーズ2.5

[v166の開発記録](development/nagi-fullbody-new-art-v3-tracking-v166/)に、「説明」の動き出しと待機復帰の[肩・後ろ髪と待機原画の重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v166/preview/explain-shoulder-idle-overlay.jpg)と[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v166/preview/v165-v166-explain-wave-ritsu.mp4)を掲載しました。 · [VTube Studioでの全身・肩の比較（無音）](development/nagi-fullbody-new-art-v3-tracking-v166/preview/v165-v166-vtube-studio-explain-shoulder.mp4)

[v165の開発記録](development/nagi-fullbody-new-art-v3-tracking-v165/)に、「説明」0.767秒の袖口下を整えた[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v165/preview/explain-0767-cuff-fringe-overlay.jpg)、[連続コマの比較](development/nagi-fullbody-new-art-v3-tracking-v165/preview/explain-cuff-fringe-transition.jpg)、[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v165/preview/v164-v165-explain-wave-ritsu.mp4)を掲載しました。 · [VTube Studioの通常・拡大比較（無音）](development/nagi-fullbody-new-art-v3-tracking-v165/preview/v164-v165-vtube-studio-explain.mp4) · [GitHub Pagesで比較動画を見る](https://tyamada.github.io/manga-prompt-kit/#nagi-phase-2-5-v165)

[v164の開発記録](development/nagi-fullbody-new-art-v3-tracking-v164/)に、「説明」の0.767秒付近で袖と毛先を整えた[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v164/preview/explain-0767-hair-sleeve-overlay.jpg)、[連続コマの比較](development/nagi-fullbody-new-art-v3-tracking-v164/preview/explain-hair-sleeve-transition.jpg)、[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v164/preview/v163-v164-explain-wave-ritsu.mp4)を掲載しました。

[v163の開発記録](development/nagi-fullbody-new-art-v3-tracking-v163/)に、「説明」の0.767秒・1.067秒の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v163/preview/explain-poses-overlay.jpg)、0.800〜0.833秒前後の[コマ比較](development/nagi-fullbody-new-art-v3-tracking-v163/preview/explain-bridge-0800-0833.jpg)、[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v163/preview/v162-v163-explain-wave-ritsu.mp4)を掲載しました。

[v162の開発記録](development/nagi-fullbody-new-art-v3-tracking-v162/)に、「説明」の新旧原画6枚の[待機原画との位置合わせ](development/nagi-fullbody-new-art-v3-tracking-v162/preview/explain-idle-joints-overlay.jpg)、[原画とモデルの重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v162/preview/explain-six-keys-overlay.jpg)、[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v162/preview/v161-v162-explain-wave-ritsu.mp4)を掲載しました。

[v161の開発記録](development/nagi-fullbody-new-art-v3-tracking-v161/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v161/preview/explain-0833-v160-v161-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v161/preview/v160-v161-explain-wave-ritsu.mp4)を掲載しました。 · [VTube Studio比較（無音）](development/nagi-fullbody-new-art-v3-tracking-v161/preview/v160-v161-vtube-studio-explain.mp4)

[「説明」0.667〜1.233秒の全身原画5枚](development/nagi-fullbody-new-art-v3-tracking-v161/motion-art/README.md) · [全身と右腕の一覧](development/nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0667-1233.jpg)

[v160の開発記録](development/nagi-fullbody-new-art-v3-tracking-v160/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v160/preview/explain-0833-v159-v160-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v160/preview/v159-v160-explain-wave-ritsu.mp4)を掲載しました。

[v159の開発記録](development/nagi-fullbody-new-art-v3-tracking-v159/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v159/preview/explain-0833-v158-v159-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v159/preview/v158-v159-explain-wave-ritsu.mp4)を掲載しました。

[v158の開発記録](development/nagi-fullbody-new-art-v3-tracking-v158/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v158/preview/explain-0833-v157-v158-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v158/preview/v157-v158-explain-wave-ritsu.mp4)を掲載しました。

[v157の開発記録](development/nagi-fullbody-new-art-v3-tracking-v157/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v157/preview/explain-0833-v156-v157-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v157/preview/v156-v157-explain-wave-ritsu.mp4)を掲載しました。

[v156の開発記録](development/nagi-fullbody-new-art-v3-tracking-v156/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v156/preview/explain02-v155-v156-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v156/preview/v155-v156-explain-wave-ritsu.mp4)を掲載しました。

[v155の開発記録](development/nagi-fullbody-new-art-v3-tracking-v155/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v155/preview/explain02-v154-v155-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v155/preview/v154-v155-explain-wave-ritsu.mp4)を掲載しました。

[v154の開発記録](development/nagi-fullbody-new-art-v3-tracking-v154/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v154/preview/explain02-v153-v154-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v154/preview/v153-v154-explain-wave-ritsu.mp4)を掲載しました。

[v153の開発記録](development/nagi-fullbody-new-art-v3-tracking-v153/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v153/preview/explain02-v152-v153-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v153/preview/v152-v153-explain-wave-ritsu.mp4)を掲載しました。

[v152の開発記録](development/nagi-fullbody-new-art-v3-tracking-v152/)に、「説明」の0.833秒付近の[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v152/preview/explain02-v151-v152-overlay.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v152/preview/v151-v152-explain-wave-ritsu.mp4)を掲載しました。

[v151の開発記録](development/nagi-fullbody-new-art-v3-tracking-v151/)に、「説明」の動き出しと待機復帰の[拡大比較](development/nagi-fullbody-new-art-v3-tracking-v151/preview/explain-transition-v150-v151.jpg)と[波音リツ音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v151/preview/v150-v151-explain-wave-ritsu.mp4)を掲載しました。

[v150の開発記録](development/nagi-fullbody-new-art-v3-tracking-v150/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v150/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v150/preview/v149-v150-wave-ritsu.mp4)を掲載しました。 · [VTube Studio比較（無音）](development/nagi-fullbody-new-art-v3-tracking-v150/preview/v149-v150-vtube-studio-wave.mp4) · [「説明」の原画比較](development/nagi-fullbody-new-art-v3-tracking-v150/explain-audit/)

[v149の開発記録](development/nagi-fullbody-new-art-v3-tracking-v149/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v149/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v149/preview/v148-v149-wave-ritsu.mp4)を掲載しました。

[v148の開発記録](development/nagi-fullbody-new-art-v3-tracking-v148/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v148/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v148/preview/v147-v148-wave-ritsu.mp4)を掲載しました。

[v147の開発記録](development/nagi-fullbody-new-art-v3-tracking-v147/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v147/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v147/preview/v146-v147-wave-ritsu.mp4)を掲載しました。

[v146の開発記録](development/nagi-fullbody-new-art-v3-tracking-v146/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v146/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v146/preview/v145-v146-wave-ritsu.mp4)を掲載しました。

[v145の開発記録](development/nagi-fullbody-new-art-v3-tracking-v145/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v145/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v145/preview/v144-v145-wave-ritsu.mp4)を掲載しました。

[v144の開発記録](development/nagi-fullbody-new-art-v3-tracking-v144/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v144/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v144/preview/v143-v144-wave-ritsu.mp4)を掲載しました。

[v143の開発記録](development/nagi-fullbody-new-art-v3-tracking-v143/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v143/preview/return-sleeve-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v143/preview/v142-v143-wave-ritsu.mp4)を掲載しました。

[v142の開発記録](development/nagi-fullbody-new-art-v3-tracking-v142/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v142/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v142/preview/v141-v142-wave-ritsu.mp4)を掲載しました。

[v141の開発記録](development/nagi-fullbody-new-art-v3-tracking-v141/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v141/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v141/preview/v140-v141-wave-ritsu.mp4)を掲載しました。

[v140の開発記録](development/nagi-fullbody-new-art-v3-tracking-v140/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v140/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v140/preview/v139-v140-wave-ritsu.mp4)を掲載しました。

[v139の開発記録](development/nagi-fullbody-new-art-v3-tracking-v139/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v139/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v139/preview/v138-v139-wave-ritsu.mp4)を掲載しました。

[v138の開発記録](development/nagi-fullbody-new-art-v3-tracking-v138/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v138/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v138/preview/v137-v138-wave-ritsu.mp4)を掲載しました。

[v137の開発記録](development/nagi-fullbody-new-art-v3-tracking-v137/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v137/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v137/preview/v136-v137-wave-ritsu.mp4)を掲載しました。

[v136の開発記録](development/nagi-fullbody-new-art-v3-tracking-v136/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v136/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v136/preview/v135-v136-wave-ritsu.mp4)を掲載しました。

[v135の開発記録](development/nagi-fullbody-new-art-v3-tracking-v135/)に、あいさつの戻りでひじ内側に残った袖地の境目の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v135/preview/elbow-fabric-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v135/preview/v134-v135-wave-ritsu.mp4)を掲載しました。

[v134の開発記録](development/nagi-fullbody-new-art-v3-tracking-v134/)に、あいさつの戻りでひじ内側に見える毛束の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v134/preview/elbow-hair-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v134/preview/v133-v134-wave-ritsu.mp4)を掲載しました。 · [GitHub Pagesで比較画像と動画を見る](https://tyamada.github.io/manga-prompt-kit/#nagi-phase-2-5-v134)

[v133の開発記録](development/nagi-fullbody-new-art-v3-tracking-v133/)に、あいさつ1.700〜1.900秒のひじと手首の[全7コマの原画比較](development/nagi-fullbody-new-art-v3-tracking-v133/preview/joint-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v133/preview/v132-v133-wave-ritsu.mp4)を掲載しました。

[v132の開発記録](development/nagi-fullbody-new-art-v3-tracking-v132/)に、あいさつ1.700〜1.900秒の上腕袖の[全7コマの原画比較](development/nagi-fullbody-new-art-v3-tracking-v132/preview/upper-arm-comparison.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v132/preview/v131-v132-wave-ritsu.mp4)を掲載しました。

[v131の開発記録](development/nagi-fullbody-new-art-v3-tracking-v131/)に、あいさつ1.70秒で残っていた縫い目の中ほどの[画素比較](development/nagi-fullbody-new-art-v3-tracking-v131/preview/seam-pixels.png)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v131/preview/v130-v131-wave-ritsu.mp4)を掲載しました。

[v130の開発記録](development/nagi-fullbody-new-art-v3-tracking-v130/)に、あいさつ1.70秒で残っていた縫い目の中ほどの[画素比較](development/nagi-fullbody-new-art-v3-tracking-v130/preview/seam-pixels.png)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v130/preview/v129-v130-wave-ritsu.mp4)を掲載しました。

[v129の開発記録](development/nagi-fullbody-new-art-v3-tracking-v129/)に、あいさつ1.70秒で残っていた縫い目の中ほどの[画素比較](development/nagi-fullbody-new-art-v3-tracking-v129/preview/seam-pixels.png)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v129/preview/v128-v129-wave-ritsu.mp4)を掲載しました。

[v128の開発記録](development/nagi-fullbody-new-art-v3-tracking-v128/)に、あいさつ1.70秒で残っていた縫い目の中ほどの[画素比較](development/nagi-fullbody-new-art-v3-tracking-v128/preview/seam-pixels.png)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v128/preview/v127-v128-wave-ritsu.mp4)を掲載しました。

[v127の開発記録](development/nagi-fullbody-new-art-v3-tracking-v127/)に、あいさつ1.70秒で残っていた縫い目の右側の[画素比較](development/nagi-fullbody-new-art-v3-tracking-v127/preview/seam-pixels.png)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v127/preview/v126-v127-wave-ritsu.mp4)を掲載しました。

[v126の開発記録](development/nagi-fullbody-new-art-v3-tracking-v126/)に、あいさつ1.70秒の袖口で画面右側の明暗差を整えた[原画比較](development/nagi-fullbody-new-art-v3-tracking-v126/preview/cuff-elbow-detail.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v126/preview/v125-v126-wave-ritsu.mp4)を掲載しました。

[v125の開発記録](development/nagi-fullbody-new-art-v3-tracking-v125/)に、あいさつ1.70秒の袖口の縫い目の画面右側を整えた[原画比較](development/nagi-fullbody-new-art-v3-tracking-v125/preview/cuff-elbow-detail.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v125/preview/v124-v125-wave-ritsu.mp4)を掲載しました。

[v124の開発記録](development/nagi-fullbody-new-art-v3-tracking-v124/)に、あいさつ1.70秒の袖口の縫い目の濃淡を調整した[原画との比較](development/nagi-fullbody-new-art-v3-tracking-v124/preview/cuff-elbow-detail.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v124/preview/v123-v124-wave-ritsu.mp4)を掲載しました。

[v123の開発記録](development/nagi-fullbody-new-art-v3-tracking-v123/)に、あいさつ1.70秒の袖口の縫い目を調整した[原画比較](development/nagi-fullbody-new-art-v3-tracking-v123/preview/cuff-elbow-detail.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v123/preview/v122-v123-wave-ritsu.mp4)を掲載しました。

[v122の開発記録](development/nagi-fullbody-new-art-v3-tracking-v122/)に、あいさつ1.70秒の縫い目の濃さとひじ側の袖外縁を調整した[原画との比較](development/nagi-fullbody-new-art-v3-tracking-v122/preview/cuff-elbow-detail.jpg)と[音声付き動画](development/nagi-fullbody-new-art-v3-tracking-v122/preview/v121-v122-wave-ritsu.mp4)を掲載しました。

[v121の開発記録](development/nagi-fullbody-new-art-v3-tracking-v121/)に、あいさつ1.70秒の袖口の縫い目とひじ側の輪郭を整えた[全身原画の重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v121/preview/full-body-overlay.jpg)と[音声付き比較](development/nagi-fullbody-new-art-v3-tracking-v121/preview/v120-v121-wave-ritsu.mp4)を掲載しました。

[v120の開発記録](development/nagi-fullbody-new-art-v3-tracking-v120/)に、あいさつ1.70秒で袖口からひじまでを調整した[全身原画の重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v120/preview/full-body-overlay.jpg)と[音声付き比較](development/nagi-fullbody-new-art-v3-tracking-v120/preview/v119-v120-wave-ritsu.mp4)を掲載しました。

[v119の開発記録](development/nagi-fullbody-new-art-v3-tracking-v119/)に、あいさつ0.27秒のひじ脇と1.70秒の前腕袖の[原画比較](development/nagi-fullbody-new-art-v3-tracking-v119/preview/art-overlay.jpg)と[音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v119/preview/v118-v119-wave-ritsu.mp4)を掲載しました。

[v118のあいさつ全82コマの比較](development/nagi-fullbody-new-art-v3-tracking-v118/wave-audit/)に、原画との重ね合わせと前後コマの確認を掲載しました。

[v118の開発記録](development/nagi-fullbody-new-art-v3-tracking-v118/)に、あいさつ1.70〜1.77秒の指の開きと前腕袖のしわの[原画比較](development/nagi-fullbody-new-art-v3-tracking-v118/preview/art-overlay.jpg)と[音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v118/preview/v117-v118-wave-ritsu.mp4)を掲載しました。

[v117の開発記録](development/nagi-fullbody-new-art-v3-tracking-v117/)に、あいさつのひじ脇の毛先・指先・前腕袖の修正、[波音リツ音声付き比較](development/nagi-fullbody-new-art-v3-tracking-v117/preview/v116-v117-wave-ritsu.mp4)を掲載しました。

[v116の各モーション・顔向きの原画比較](development/nagi-fullbody-new-art-v3-tracking-v116/art-audit/)では、4動作と顔の左右往復を同じ画角で照合しています。

[v116の開発記録](development/nagi-fullbody-new-art-v3-tracking-v116/)に、左へ向く途中から正面復帰までの前髪・こめかみ・耳と顎の修正、[原画との重ね合わせ](development/nagi-fullbody-new-art-v3-tracking-v116/preview/left-turn-overlay.jpg)と[音声付き比較](development/nagi-fullbody-new-art-v3-tracking-v116/preview/v115-v116-ritsu.mp4)を掲載しました。

[v115の開発記録](development/nagi-fullbody-new-art-v3-tracking-v115/)に、41枚の途中原画、待機・モデルとの重ね合わせ、パーツの切り出し、[波音リツ音声付き通し比較](development/nagi-fullbody-new-art-v3-tracking-v115/preview/v114-v115-continuity-ritsu.mp4)を掲載しました。

[v114の開発記録](development/nagi-fullbody-new-art-v3-tracking-v114/)に、16姿勢の前後を調整した通しモーション、波音リツの音声付き同画角比較、VTube Studioでの再生確認を掲載しました。

[v113の開発記録](development/nagi-fullbody-new-art-v3-tracking-v113/)に、新規全身原画16枚との位置合わせと、姿勢ごとの切り出し、原画・v112・v113の同じ画角の比較動画を掲載しました。

[v112の開発記録](development/nagi-fullbody-new-art-v3-tracking-v112/)に、VTube Studioで「説明」の目元が隠れる原因と、v111との実機比較を掲載しました。
カメラを切った状態で左右の目を片方ずつ開閉した結果は、[GitHub Pagesの通し比較](https://tyamada.github.io/manga-prompt-kit/#nagi-v112-explain-blinks)で確認できます。

[v111の開発記録](development/nagi-fullbody-new-art-v3-tracking-v111/)に、「説明」の差し出し途中と戻し途中でひじ下の後ろ髪の縁を整えた結果と、[VTube Studio実機の通し比較](development/nagi-fullbody-new-art-v3-tracking-v111/vts-check/v110-v111-vts-explain.mp4)を掲載しました。[v110の原画比較](development/nagi-fullbody-new-art-v3-tracking-v110/) · [フェーズ2.5の制作履歴](development/nagi-fullbody-phase-2-5/)

## フォルダー

| フォルダー | 内容 |
|---|---|
| `source/` | 正面全身の原画PNG |
| `development/` | 分割PSD、口リグ、Viewer用モデル、モーション、比較資料 |
| `docs/` | 参照元・制作条件・Windowsへの引き継ぎ |
| `prompts/` | 組み込み画像生成ツールに渡した生成・修正プロンプト |
| `verification/` | 画像仕様とSHA-256 |

生成画像は新規原画であり、参照プロフィールの採用を取り消したり、Live2D用デザインの最終承認を表すものではありません。パーツ分け時は髪・顔・胴・腕の重なり部分の描き足し、解像度、輪郭とアルファを確認してください。

[制作・参照記録](docs/production.md) · [Windowsへの引き継ぎ](docs/windows-handoff.md) · [CC BY 4.0](LICENSE.md)

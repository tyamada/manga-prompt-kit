# 小坂こよみのLive2D制作依頼

Qiita「マンガ制作」シリーズ第12回の参照資料。日時はすべて日本時間（JST）。送信済みの依頼本文と画像生成に渡した本文を、改行を維持して掲載します。

- [新しい参考イラストを描く方法に変更](#new-reference-illustrations)
- [採用原画を基準に原画修正版を開始](#approved-art-revision)
- [全身原画版v6の画像生成指示](#v6-image-prompts)
- [原画修正版v2の画像生成指示](#art-revision-v2-image-prompts)

<a name="new-reference-illustrations"></a>
## 新しい参考イラストを描く方法に変更

2026年12月6日。対象はVTube Studio全身版v27を照合対象とした新規開発と、全身原画版v5からv6にかけての40ポーズです。全身立ち絵を新規に描く際、v5の描画は比較用として扱い、作画にはポーズの演技意図を使うよう指定しました。[照合対象のv27](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) · [v6の公開コミット](https://github.com/tyamada/manga-prompt-kit/commit/3209276)

### 18:45 筆者が送った当初の依頼（全文）

````text
小坂こよみのVTube Studio用Live2D全身モデルを、瀬尾凪の全身版で使った手順を参考にして制作してください。こよみの原画、顔立ち、衣装、表情、採用音声Iを使い、既存版を残して次の開発版に保存してください。



まずMacの作業ブランチと公開版を照合してください。公開資料ではこよみのVTube Studio全身版v27まで確認できます。Macに後続版があれば、その版の編集用CMO3と検証結果を確認したうえで基準版を決めてください。すでにできている工程は確認して引き継ぎ、未完了の工程から進めてください。[こよみ全身版v27の資料](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) · [凪の全身版の開発履歴](https://tyamada.github.io/manga-prompt-kit/#nagi-live2d)

### 制作手順

1. **全身の作画とパーツを確認する。** 既存の全身立ち絵と動作途中の参考画を確認し、必要な箇所だけパーツを切り出します。肩・ひじ・手首、髪の下の胴体など、腕や上体を動かすと見える下地に不足があれば描き足してください。
2. **回転軸と袖のつながりを整える。** Cubism Editorで胴体→肩→ひじ→手首の親子関係を確認し、袖口と手首の軸を合わせてください。深く曲げた姿勢では、袖の内側に布のたまりを作り、外側の輪郭をなだらかにします。v27で調整した右ひじの連続性を保ち、既存の袖素材を変更する場合は、ひじの高さ・前腕の長さ・袖口の位置を同じ姿勢で比較してください。[凪の回転デフォーマ](https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/nagi/development/nagi-fullbody-underpaint-rig-v2) · [凪の袖変形](https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/nagi/development/nagi-fullbody-sleeve-warp-v3)
3. **既存の手の演技と表情を組み合わせる。** こよみの手を振る・指をさす・こぶしを作る動作を使い、動き始め、途中、決め姿勢、待機への戻りを確認してください。顔の向き、左右のまばたきと眉、視線、口パク、呼吸を同時に動かし、前髪とまぶた、髪と肩、ひじと袖口に隙間や二重線が出ないか確認してください。
4. **MacのSteam版VTube Studioで確認する。** SDK 5.0対応のランタイムを別フォルダーに書き出し、既存の演技をホットキーから呼び出してください。単独再生に加え、演技の途中で別の演技に切り替えたとき、腕が急に落ちたり、待機姿勢に戻れなくなったりしないか確認してください。実カメラ・マイク・物理キーを使えない場合は公式APIで確認を進め、実機で未確認の項目を記録してください。[凪のVTube Studio確認例](https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/nagi/development/nagi-fullbody-transitions-v16)

### 納品

- 編集用CMO3と、更新した場合は分割PSD
- VTube Studio用SDK 5.0の配布ZIPと `.model3.json` の場所
- 同じ画角・同じ採用音声Iでの修正前後の比較動画と、こよみ単体の音声付き通し再生
- 変更した箇所、ホットキー、確認済みの条件、未確認の項目、版番号とコミットID

動画には **VOICEVOX:春日部つむぎ** のクレジットを入れ、採用音声Iの利用条件を確認してください。完成した開発版をリポジトリに保存し、READMEとGitHub Pagesのこよみ欄を更新してコミットしてください。作業で開いたCubism EditorとCubism Viewerは、確認後に閉じてください。
````

### 18:58 筆者が送った新規開発への変更（全文）

````text
v27版を使わないで、イラストを元に必要なパーツを切り出して新規に開発してください。
````

### 21:21 筆者が送った参考立ち絵の依頼（全文）

````text
各モーションの視点・終点・中間点の設定を指示して全身立ち絵のイラストを作成してください。v5のモーションの表示と比較してください。
````

### 21:22 筆者が送った用語の訂正（全文）

````text
視点は始点が正しいです。誤記でした。
````

### 21:25 筆者が送った測定値を使わない指定（全文）

````text
各モーションの視点・終点・中間点の意図を指示して全身立ち絵のイラストを作成してください。v5の画像から測定した値は使わないでください。v5のモーションの表示と比較してください。
````

<a name="approved-art-revision"></a>
## 採用原画を基準に原画修正版を開始

2026年12月11日。対象は、こよみの全身原画版v9を動作・追従の出発点にした原画修正版v1と、全姿勢を描き直したv2です。筆者が三輪くるみの制作チャットで引き継ぎを依頼し、ChatGPTが作った文面がこよみの制作チャットに送信されました。原画修正版の公開版はv24です。[出発点の全身原画版v9](https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v9/README.md) · [参考にしたくるみ原画修正版v1](https://github.com/tyamada/manga-prompt-kit/blob/a8e9f6a60c6a5ead7b5a64407c6c327ea6ecba71/live2d/kurumi/development/art-revision-v1/README.md) · [こよみ原画修正版v24の公開コミット](https://github.com/tyamada/manga-prompt-kit/commit/a20472d890c07c61ebaebfa5db7508e465943f98)

### 17:02 筆者がくるみ制作チャットで送った引き継ぎ依頼（全文）

````text
原画修正版の制作手順をまとめて、こよみLive2D制作チャットに、Live2Dモデルの全面作り直しを依頼してください。
````

### 17:03 ChatGPTが作成し、こよみ制作チャットへ送信した文面（全文）

````text
小坂こよみのLive2D全身モデルを、三輪くるみの「原画修正版」で採用した工程を参考に、原画整理からCubismのリグ・モーション・VTube Studio用データの書き出しまで全面的に作り直してください。下の手順を使って実制作を開始してください。

1. **基準版と素材を確定する。** この制作チャットの履歴、手元の編集原本とGitHubの公開版を照合してください。VTube Studio用の全身原画版v9を動作・追従の出発点とし、v38以降の顔の試作も調べて、採用済みの顔立ち・表情・追従と、未採用の大角度試作を区別してください。こよみ自身の採用済みの待機全身原画を選び、ファイルと版を記録してください。既存のモデルや作業を保全し、別の開発版で進めてください。
2. **全身原画をそろえてから切り出す。** 各動作の入り・途中・決め姿勢・戻りに使う全身立ち絵を集め、不足分を作ってください。同一キャンバスで待機原画に重ね、顔・あごと首・髪・肩・襟・リボン・シャツ・スカート・手足の輪郭と位置を確認し、動きに必要な変化を保ちながら形や大きさのばらつきを直してください。立ち足の足裏と接地位置を固定し、重心移動では胴の横移動量を記録してください。揃えた全身絵から、顔パーツと上腕袖・前腕袖・袖口・手など、その姿勢で使う部分を切り出してください。修正前後の重ね合わせも保存してください。
3. **リグとモーションを作り直す。** 肩・ひじ・手首を基準に袖と手を合わせ、関節補間と必要な中間原画を用意してください。髪や襟、袖口、裾の二重輪郭や隙間を途中フレームで確認してください。v9に収録済みの動作を棚卸しし、各動作の入りと戻りを補間してください。重心移動など全身原画を使う動作は専用の姿勢・表示パラメーターで制御し、終了時は待機原画との重なりで表示を切り替えてから姿勢値を戻してください。
4. **顔と追従を移植する。** こよみの採用済み表情から眉・まぶた・口を個別にキーフォーム化し、通常顔との中間形状を作ってください。目の細さは開眼入力への倍率、表情の開口は発話入力への加算として合成してください。口の左右位置は鼻を基準に揃え、顔の向きや口の開閉途中でも輪郭に二重線や急なぼやけが出ないようにしてください。収録済み音声を使った紹介動画の同期と、VTube Studioでのカメラ・マイクの追従を別々に検証してください。音声を使う場合はこよみの採用音声Iと既存のクレジットを引き継いでください。
5. **書き出しと検証を行う。** 編集原本（CMO3）、SDK 5.0のVTube Studio用データ、採用原画と再生成手順をまとめてください。Cubism Coreで入力・中間姿勢・終端を確認し、VTube Studioで各動作の入り、再生中、終了直後と待機復帰を確認してください。実カメラ・マイクの確認ができる場合は、入力値・モデル出力・画面上の反応を記録し、未確認項目にはその旨を記載してください。原画の重ね合わせ、動作の修正前後の比較動画、制作履歴を保存してください。公開・プッシュについては、この依頼と別にユーザーから指定がある場合に進めてください。

参照資料
- こよみ全身原画版v9 https://github.com/tyamada/koyomi-live2d/blob/c5800c25cc6d6ac705c7cacc79532103cc837e90/development/illustration-fullbody-v9/README.md
- くるみ原画修正版v1の全身原画・編集原本・再生成手順 https://github.com/tyamada/manga-prompt-kit/blob/a8e9f6a60c6a5ead7b5a64407c6c327ea6ecba71/live2d/kurumi/development/art-revision-v1/README.md
- くるみの表情の合成方法 https://github.com/tyamada/manga-prompt-kit/blob/a8e9f6a60c6a5ead7b5a64407c6c327ea6ecba71/live2d/kurumi/development/art-revision-v1/six-expressions/README.md
- くるみの重心移動と待機復帰の実機記録 https://github.com/tyamada/manga-prompt-kit/blob/a8e9f6a60c6a5ead7b5a64407c6c327ea6ecba71/live2d/kurumi/development/illustration-fullbody-history.md#art-revision-weight-shift-idle-return-vts-check
- くるみ口元修正版のモデルと検証 https://github.com/tyamada/manga-prompt-kit/blob/a8e9f6a60c6a5ead7b5a64407c6c327ea6ecba71/live2d/kurumi/development/art-revision-v1/mouth-vts-v1/README.md
````

### 17:18 筆者が送った立ち絵の描き直し依頼（全文）

````text
各動作の入り・途中・決め姿勢・戻りに使う全身立ち絵を調べ、イラストを作り直してください。同一キャンバスで待機原画に重ね、顔・あごと首・髪・肩・襟・リボン・シャツ・スカート・手足の輪郭と位置を確認し、動きに必要な変化を保ちながら形や大きさのばらつきを直してください。立ち足の足裏と接地位置を固定し、重心移動では胴の横移動量を記録してください。揃えた全身絵から、顔パーツと上腕袖・前腕袖・袖口・手など、その姿勢で使う部分を切り出してください。修正前後の重ね合わせも保存してください。
````

### 17:19 筆者が送った全イラストの描き直しの指定（全文）

````text
各動作の入り・途中・決め姿勢・戻りに使う全身立ち絵を調べ、全てのイラストを作り直してください。同一キャンバスで待機原画に重ね、顔・あごと首・髪・肩・襟・リボン・シャツ・スカート・手足の輪郭と位置を確認し、動きに必要な変化を保ちながら形や大きさのばらつきを直してください。立ち足の足裏と接地位置を固定し、重心移動では胴の横移動量を記録してください。揃えた全身絵から、顔パーツと上腕袖・前腕袖・袖口・手など、その姿勢で使う部分を切り出してください。修正前後の重ね合わせも保存してください。
````

<a name="v6-image-prompts"></a>
## 全身原画版v6の画像生成指示

2026年12月6日 21:25。対象は全身原画版v5からv6へ反映した40ポーズです。[v6の公開コミット](https://github.com/tyamada/manga-prompt-kit/commit/3209276)

出所はChatGPTが画像生成ツールへ実際に渡した指示の本文です。8件とも全文です。参照画像の非公開のローカルパスは、本文とは別の添付指定に含まれていたため公開記録から伏せています。

<details>
<summary>あいさつの手振り</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: あいさつの手振り
1. Start standing evenly with the right hand relaxed beside the skirt, opening its fingers as an invitation.
2. Lift the upper arm a little out from the shoulder; fold the elbow and let the hand follow naturally past the chest line.
3. Make the greeting legible with a relaxed open palm near the side of the face, fingers separated and a small outward wrist tilt; elbow stays lower than the hand.
4. Release the wrist, let the elbow come down, and begin to relax the fingers as the hand passes the waist.
5. Return to the same relaxed stance with both arms beside the skirt.
````

</details>

<details>
<summary>ひらめきの指立て</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: ひらめきの指立て
1. Start upright with the right arm down and fingers loosely grouped.
2. As the elbow bends, extend the index gradually; keep the upper arm near the torso and the wrist aligned with the forearm.
3. Raise the index beside the cheek, precisely one finger pointing upward; the thumb lightly rests against the folded middle, ring, and little fingers.
4. Lower the forearm through chest level and relax the index; show the middle and ring fingertips as distinct shapes.
5. Return to the original stance with a relaxed right hand.
````

</details>

<details>
<summary>ガッツポーズ</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: 小さなガッツポーズ
1. Start with arms down and the right fingers beginning to curl.
2. Lead with the elbow; close the fingers into the palm as the forearm rises. The thumb wraps outside with a relaxed wrist.
3. Hold a small fist between shoulder and cheek height, right upper arm still close to the body; express upbeat determination without lifting either foot.
4. Open the elbow and lower the still partly curled hand, with the thumb starting to release.
5. Recover to the initial relaxed stance with the fingers softly open.
````

</details>

<details>
<summary>手のひらを返して説明</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: 手のひらを返して説明
1. Start upright, shoulders relaxed, right arm hanging near the skirt and hand loosely open.
2. Bend the elbow a little and carry the forearm diagonally forward. Show the hand edge-on during outward supination, with natural connected, fully visible fingertips.
3. Present an open palm at lower chest to waist height, facing distinctly upward as if supporting an invisible small object. Keep elbow only moderately bent, arm length and cuff connection anatomically consistent.
4. Bring the forearm inward and down; the hand rolls from upward toward edge-on, unfolding into a relaxed side silhouette. Fingers remain connected and fully opaque.
5. Right arm returns to the side, relaxed hand beside the skirt.
````

</details>

<details>
<summary>お礼のおじぎ</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: お礼のおじぎ
1. Start upright, shoulders relaxed, hands near the side seams of the skirt, both feet flat.
2. Hinge gently at the hips; the shoulders travel slightly forward and lower, while the head and gaze follow a beat later. Gently guide both hands toward the fronts of the thighs.
3. In a shallow thankful bow, show more of the crown and a lowered gaze with the face's original width; hips remain over the feet, waist overlaps naturally, shoulders and arms retain their widths and lengths. Hands near front of thighs, fingers together.
4. Lead the return with the torso; the chin comes back a little later. Keep the original arm lengths and all shoe contact points fixed.
5. Return upright to the original stance with relaxed hands.
````

</details>

<details>
<summary>重心移動</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: 待機中の重心移動
1. Begin centered between both planted shoes, knees gently relaxed and shoulders level.
2. Transfer a little weight through the pelvis toward the image-left leg, easing the free knee; the chest and head follow gently. Both shoes fixed.
3. Pass back through the centered stance. The head keeps its full size and the hands remain calm.
4. Transfer slightly toward the image-right leg as a mirror of the first transfer, with a modest natural counter-tilt of the shoulders. Both shoes fixed.
5. Return to the same neutral center as the opening so the sequence can loop without a jump.
````

</details>

<details>
<summary>自己紹介</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: 自己紹介
1. Start centered with hands relaxed and a calm speaking smile.
2. Give a brief open right palm greeting next to the shoulder or cheek; mouth gently open while speaking.
3. On an idea, raise a single index beside the cheek; shoulders relaxed and left arm still down.
4. Hold a small right fist near shoulder height on the upbeat phrase, with an easy, bright expression.
5. Lower and relax the hand, ending centered in a warm smile.
````

</details>

<details>
<summary>説明・お礼の通し</summary>

````text
Draw a NEW production anime character pose sheet as five distinct full-body illustrations of the same original character. Plain very light ivory background, no lettering, no labels, no panel borders, no shadows on the ground, no props. One single horizontal row with exactly FIVE evenly spaced nonoverlapping figures, all head-to-toe, with room around hands. Orthographic straight-on front view, fixed camera, constant scale, matched proportions and ground line with both shoes in exactly the same footprint in every panel. The single attached image is the ORIGINAL CHARACTER DESIGN reference only. Retain her recognizable short warm chestnut bob, brown eyes, one rectangular coral hair clip on her own right (image left), coral cardigan with ribbed cuffs and two pockets, white collar and red ribbon, dark navy pleated skirt, navy knee socks and brown loafers. Thin clean lines, flat base colors and crisp anime cel shadows. Right means her right (image left). Render anatomically plausible shoulder, elbow, and wrist connections, consistent upper arm/forearm lengths. Keep natural coherent solid fingertips. Do not add extra fingers. Compose the drawings from these independent acting directions, exactly in the specified left-to-right order.
Motion: 説明・お礼・重心移動の通し
1. Start with both feet planted and eyes forward, hands relaxed.
2. Open the upward right palm at waist level to explain while speaking; preserve shoulder and wrist connection.
3. Offer a small thankful frontal bow from the hips, right hand lowered and both hands softly aligned near the fronts of the thighs; head stays full-size.
4. After rising, shift a little weight toward image right while keeping both soles fixed and arms relaxed.
5. Return to center at the end with natural resting hands and a calm expression.
````

</details>


<a name="art-revision-v2-image-prompts"></a>
## 原画修正版v2の画像生成指示

2026年12月11日 17:20。対象は原画修正版v2の40ポーズです。採用原画と各動作の絵コンテを参照画像として指定しました。[原画修正版v24の制作と検証](https://github.com/tyamada/manga-prompt-kit/commit/a20472d890c07c61ebaebfa5db7508e465943f98)

出所はChatGPTが画像生成ツールへ実際に渡した指示の本文です。8件とも全文です。参照画像の非公開のローカルパスは、本文とは別の添付指定に含まれていたため公開記録から伏せています。

<details>
<summary>あいさつの手振り</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 at sides and relaxed, 2 right elbow bends near waist and palm opens in front of chest, 3 open palm beside right cheek waving, 4 hand turned down lowering past waist, 5 arms relaxed at sides. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>ひらめきの指立て</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 both arms relaxed, 2 right elbow bends with the hand loosely curled at mid-chest, 3 RIGHT forearm held vertically with exactly one index finger extended next to right cheek, 4 index finger relaxes while lowering past chest, 5 both arms relaxed. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>ガッツポーズ</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 relaxed standing, 2 elbow bends and loosely clenched right fist lifts to lower chest, 3 right fist lifted beside right shoulder, 4 right fist relaxes and lowers past waist, 5 both arms at sides. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>手のひらを返して説明</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 relaxed standing arms at sides, 2 right forearm angled toward viewer-left and palm turns from edgewise, 3 right elbow slightly bent beside torso with forearm extending to viewer-left and palm facing UP holding nothing, 4 hand returns edgewise while right forearm lowers, 5 arms at sides. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>お礼のおじぎ</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 upright standing, 2 starting to bow and hands approaching thighs, 3 deepest modest forward bow with eyes looking down and both hands symmetrical on front of thighs, 4 partially standing back up with hands still in front, 5 tall again with arms relaxed and at sides. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>重心移動</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 centered waiting stance, 2 subtle body weight shifting viewer-right with torso center 18 px to right on 1024 canvas and matching hip, 3 center, 4 subtle body weight shifting viewer-left with torso center 16 px to left and matching hip, 5 centered waiting. Tilt is subtle and the shoes stay identical at the same positions for all five. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>自己紹介</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 upright friendly speaking with hands at sides, 2 right-hand open wave beside cheek, 3 cheerful speaking while right index finger points up beside cheek, 4 small right-fist cheer with relaxed smiling eyes, 5 relaxed friendly smile upright. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

<details>
<summary>説明・お礼の通し</summary>

````text
Production art redraw. Create exactly FIVE individual full-body drawings of the same original character Koyomi in a single wide horizontal row, left to right, with generous transparent gaps and no contact or overlap between figures. The first reference is the definitive character reference. The second reference is a storyboard of the exact five poses to redraw in order. Use fixed straight-on orthographic camera straddling a fixed invisible floor line, same 7-head-tall proportions, unchanged chestnut bob hair silhouette, one coral square barrette on viewer left, brown eyes, rosy coral buttoned cardigan, white pointed sailor-like shirt collar, red bow ribbon, navy pleated knee-high skirt, dark navy knee socks, brown loafers. Clean flat 2D Japanese anime cel colors and thin warm ink. Keep anatomical details and seams especially cuffs and elbows; hands have five anatomically correct non-duplicated fingers. Keep LEFT and RIGHT shoe soles anchored at the same height and width. Preserve SAME head width and volume, collar and ribbon placement, cardigan pockets and buttons, sleeve and skirt dimensions as the first reference. Five separate poses: 1 upright with arms at sides, 2 friendly explanation with her right hand palm up, slightly extended to viewer-left, 3 modest bow with hands in front of thighs and eyes lowered, 4 slight weight shift viewer-right with arms lowered, 5 centered relaxed stance. Character's own right appears at viewer-left. True alpha, no text, no gradients outside art, no ground shadow, no guides. Every person must show the entire head and both shoes with space above and below. No extra figures.
````

</details>

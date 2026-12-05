# 瀬尾凪 顔角度XYZ v36（あいさつの途中姿勢・開発版）

[SDK 5.0試作ZIP](nagi-v36-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v36-gestures/nagi-v36-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v36.cmo3) · [基準のv35](../nagi-angle-xyz-v35/)

[既存の途中姿勢の全身立ち絵](../nagi-angle-xyz-v33/nagi-v33-wave-mid-pose-art.png)から、肘の布のたまりと袖口の作画を取り込みました。右腕の途中姿勢に合わせて作画を変形し、腕を上げる途中と下ろす途中で袖に厚みが出るようにしています。袖の補足作画は前後の姿勢に合わせてなじませました。腕を下ろすときは、手首を軽く返して待機姿勢へ戻します。あいさつの尺は2.2秒です。

## 比較と確認

- [VTube Studioの実機比較](nagi-v35-v36-wave-vts-comparison.png)は上段v35、下段v36です。VTube Studioでは最終v36の画面ボタン1から、通常速度と0.4倍速であいさつを再生しました。上げ下げでの袖の厚み、手首と袖口のつながり、手振り中の髪と袖の重なり、待機姿勢への戻りを確認しました。
- [通常速度の全身比較](nagi-v35-v36-wave-full-normal.mp4) · [0.4倍速の肘・手首の拡大比較](nagi-v35-v36-wave-detail-slow.mp4)。左がv35、右がv36です。Cubism Coreで同じ時刻を描画した無音の比較です。
- SDK 5.0互換で書き出し、試作ZIPの参照先を確認しました。

### 「説明」と「お礼」の追加確認

Windows版VTube Studioで、正面のv36を画面ボタン2「説明」と3「お礼」で通常再生しました。[実機画像](nagi-v36-presentation-thanks-vts.png) · [v35とv36の0.4倍速比較](nagi-v35-v36-presentation-thanks.mp4)（無音、左v35・右v36）

- **説明**は、手を出している間もv36の袖に厚みがあり、袖口と手首がつながったまま待機姿勢へ戻りました。髪が袖を横切る箇所は確認したフレームにありませんでした。
- **お礼**は、右腕を体側に寄せてから待機姿勢へ戻りました。Cubism Coreで同じ時刻を描画した演技区間の124コマは、v35とv36で画素が一致しました。

追加確認後もv36のモデルとモーションは同じ版です。

### 表情・発話・手の演技の組み合わせ

波音リツの既存ナレーションに合わせた口パクと、顔の向き・視線・まばたき・呼吸に、「あいさつ」「説明」「お礼」を重ねた約13秒の確認用モーションを、Windows版VTube Studioで通し再生しました。あいさつでは顔角度Xの左右端（−30〜+30度）を含めて、前髪とまぶた、髪と肩、袖口と手首の重なりを確認しました。「説明」と「お礼」にもまばたきと視線移動を重ね、3種類とも発話用の口形と手の演技が同じ区間で動くことを確認しました。

[VTube Studioの実機画像](nagi-v36-gestures-combined-vts.png) · [波音リツの音声付き通し動画](nagi-v36-ritsu-gestures-combined.mp4)（Cubism Coreで同じモーションを描画。左に全身、右に上半身の拡大を表示）

### VTube StudioのAPI入力での確認

Windows版VTube Studio 1.35.10にv36を読み込み、公式APIでカメラの顔検出を模した信号と口の開閉・微笑みを合成入力しました。入力を続けながら手の演技をホットキーで呼び出し、モデルのパラメータ値を206点記録しました。[VTube Studio公式API仕様](https://github.com/DenchiSoft/VTubeStudio#feeding-in-data-for-default-or-custom-parameters)

| 操作 | 測定点 | 結果 |
| --- | ---: | --- |
| あいさつ | 50 | 手を上げて振り、腕と手首が待機値に戻った |
| 説明 | 49 | 手を前に出し、腕と手首が待機値に戻った |
| お礼 | 49 | 腕を体側に寄せ、腕と手首が待機値に戻った |
| あいさつ → 説明 | 58 | 約0.83秒で説明を呼び出し、説明の腕の値を経て待機値に戻った |

全ケースで、腕が動いている間に顔の向き・傾き、縦横の視線、左右それぞれの片目閉じ、左右の眉、微笑みを保った口の開閉、胴体の動きと呼吸の変化を測定しました。実カメラの顔追跡と実マイクの音声検出は未検証です。[入力値とモデルの測定値（JSON）](nagi-v36-vts-api-results.json)

[モデルと作画の利用条件](../../LICENSE.md) · [VOICEVOX:波音リツ](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [波音リツの利用規約](https://www.canon-voice.com/terms/)

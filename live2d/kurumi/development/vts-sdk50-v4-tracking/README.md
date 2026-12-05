# 三輪くるみ VTube Studio用開発版 v4

公開v3（`ba54463`）を基準に、左右の眉入力を分け、胸元に胴体X・Yの変形を追加しました。作業開始時点のリモート `main` は `60c1a94` で、v3の内容は公開時点と一致しました。

- [設定付きSDK 5.0モデルZIP](kurumi-vts-sdk50-v4-tracking.zip)
- [編集用CMO3](source/kurumi-vts-v4.cmo3) · [model3.json](runtime/kurumi-vts-v1.model3.json)
- [v3・v4固定画角の比較動画](kurumi-v3-v4-comparison.mp4) · [音声付き紹介モーション](kurumi-v4-introduction.mp4)
- [Cubism Coreによる頂点差の測定](core-check.csv) · [利用条件](LICENSE.md)

ZIPを展開し、`kurumi-vts-sdk50-v4-tracking` フォルダーを VTube Studio の `Live2DModels` に配置します。既存モデルと別名で表示されます。画面ボタン4で、眉と胴体の動きを重ねた紹介モーションを再生できます。既存の紹介モーションもランタイムに収録しています。

| 操作 | VTube Studio入力 → Live2D出力 | 同梱設定 |
| --- | --- | --- |
| 左右の眉 | `BrowLeftY`／`BrowRightY` → `ParamBrowLY`／`ParamBrowRY` | 入力0〜1、出力−0.7〜+0.7、中立0.5 |
| 顔の上下・傾き | `FaceAngleY`／`FaceAngleZ` → `ParamAngleY`／`ParamAngleZ` | 各−12〜+12、−10〜+10 |
| 縦視線 | `EyeRightY` → `ParamEyeBallY` | −1〜+1 |
| 胴体X・Y | `FacePositionX`／`FacePositionY` → `ParamBodyAngleX`／`ParamBodyAngleY` | 入力−1〜+1、出力−10〜+10 |
| 胴体Z | `FaceAngleZ` → `ParamBodyAngleZ` | 入力−10〜+10、出力−3〜+3。顔の傾きと連動 |
| 開口・口形 | `MouthOpen`／`MouthSmile` → `ParamMouthOpenY`／`ParamMouthForm` | 独立した割り当て |
| 呼吸 | 待機モーション → `ParamBreath` | 既存設定を使用 |

既存の胴体Zの上半身ワープにX・Yのキーを加えました。変形は胸元を中心に効き、顎より上では影響を抑えています。Coreで胴体X・Yを単独で+10にしたとき、ブラウスの頂点変位はそれぞれ最大13.5 pxと10.5 pxでした。v3ではどちらも0 pxです。X・Yが0のまま顔角度、まばたき、発話、呼吸、胴体Zを重ねた9条件では、v3との頂点位置の差は0.005 px未満でした。テクスチャ、目のクリッピング、口パクの曲線は保持しています。

## 動画で確認する時刻

- 比較動画は左がv3、右がv4です。0〜4秒は左眉、4〜8秒は右眉、8〜12秒は胴体X、12〜16秒は胴体Yです。眉のv3側は左右の入力を共通入力に換算しています。
- 通し動画は約20秒です。2秒で左眉と発話、4.3〜5.2秒で胴体Xと右眉、7.6秒で胴体Y、11.2秒と15秒で逆方向の胴体の動きを確認できます。顎と首、前髪とまぶた、髪と肩は固定画角で比較できます。

映像はCubism Coreで同じ画角から書き出しました。通し動画はv1比較動画の既存音声 **VOICEVOX:四国めたん（ノーマル）** を、口パクと同じタイミングで収録しています。合成音声はCC BY 4.0の対象外です。[音声の条件とクレジット](LICENSE.md)

実カメラ・マイクによる追従と配信ソフトとの連携は未確認です。

## Steam版 VTube Studio の合成入力試験

Mac版1.35.10でv3・v4をそれぞれ読み込み、各47メッシュを取得できました。Public APIで顔X 0°・−8°・+8°の各11条件を検証しました。両版で紹介モーションの通し再生中に開口を計測し、再生後に合成入力への追従が戻ることを確認しました。下表は顔X 0°の安定後の出力です。

| 操作 | v3 | v4 |
| --- | --- | --- |
| 顔の上下 | 7.86 | 7.98 |
| 顔の傾き・胴体Z | 7.86 / 2.35 | 7.98 / 2.39 |
| 縦視線 | 0.55 | 0.55 |
| 左眉入力 | 0.34 / 0.34 | 0.70 / 0.00 |
| 右眉入力 | -0.34 / -0.34 | 0.00 / -0.70 |
| 胴体X | 0.00 | 7.00 |
| 胴体Y | 0.00 | -7.00 |

- [v3の追従CSV](verification/kurumi-vts-sdk50-v3-seams-vts-tracking.csv) · [v3の紹介再生CSV](verification/kurumi-vts-sdk50-v3-seams-vts-introduction.csv)
- [v4の追従CSV](verification/kurumi-vts-sdk50-v4-tracking-vts-tracking.csv) · [v4の紹介再生CSV](verification/kurumi-vts-sdk50-v4-tracking-vts-introduction.csv)

固定画角のCore描画では、v4で入力した側の眉だけが動き、胴体X・Yで胸元が移動します。VTube Studioの同梱設定では胴体Zは顔の傾き入力に連動します。

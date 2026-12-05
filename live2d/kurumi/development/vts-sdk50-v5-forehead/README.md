# 三輪くるみ VTube Studio用開発版 v5

基準は SDK 5.0 版 [v4](../vts-sdk50-v4-tracking/README.md)（`b4c1d94`）です。半目や斜め向きで前髪の下に見える線を、v3とv4の両方で再現しました。顔の塗りに残っていた毛束の切り抜き跡のうち、額の内側に出る箇所を周囲の肌色になじませました。

- [SDK 5.0設定付きZIP](vts-sdk50-v5-forehead.zip)
- [編集用CMO3](source/kurumi-vts-v5.cmo3) · [model3.json](runtime/kurumi-vts-v1.model3.json)
- [固定画角比較](v4-v5-forehead-comparison.jpg)（左v4、右v5）
- [利用条件](LICENSE.md)

比較画像は顔X −8°・+8°・0°で、半目、両目閉眼、開眼、左右それぞれの片目閉眼を確認したものです。視線、発話形状、眉、呼吸、胴体X・Yも重ねました。Cubism EditorのSDK 5.0設定で再書き出しし、v4とMOC3がバイト単位で一致すること、テクスチャのアルファが一致すること、変更が顔のテクスチャ領域のRGBに収まることを確認しました。配布設定のモデル名とIDを分けているため、ZIPはv4と併存できます。

MacのSteam版 VTube Studio 1.35.10で、正面と顔X ±8°の合成入力をそれぞれ11条件で再試験しました。紹介モーションでの開口と、再生後に合成入力へ戻ることも確認しました。実カメラ・マイクへの追従は未確認です。襟付近には細い線が残っています。

- [追従CSV](verification/vts-sdk50-v5-forehead-vts-tracking.csv) · [紹介再生CSV](verification/vts-sdk50-v5-forehead-vts-introduction.csv) · [試験結果](verification/vts-sdk50-v5-forehead-vts.json)

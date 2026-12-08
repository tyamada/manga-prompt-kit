# 三輪くるみ 全身原画版 v13（表情補間の開発版）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

基準は [全身原画版 v12](../illustration-fullbody-v12/README.md) の公開コミット [`9710c05`](https://github.com/tyamada/manga-prompt-kit/commit/9710c0526c663a4125a1aebb9d9255e38e1f10cd) です。通常、笑顔、笑い、得意げ、驚き、困り顔の採用全身原画を参照し、それぞれの眉、まぶた、口の見え方を表情に反映しました。

- [全身と顔の比較動画（12秒・無音）](preview/kurumi-v13-expression-inbetweens.mp4)
- [原画・中間・最大強度の比較画像](verification/expression-inbetweens.jpg)
- Cubism Editorの編集用 CMO3
- VTube Studio用 SDK 5.0 ZIP
- [Cubism Coreの検証結果](verification/core-check.json)

## 表情の入力

全身原画で選んだ表情の特徴を、顔パーツのキーフォームと表情ファイルに設定しました。眉頭の上下差には得意げ・困り顔の両端を、口の輪郭には困り顔の浅い閉口と驚きの縦長の開口を与えました。口の開きが 0.035〜0.15 の間は、閉じ口と開き口の表示を段階的に入れ替えます。

まぶたを細める表情は開眼入力に倍率をかけるので、まばたき入力がゼロなら閉じます。表情に開口量を加える場合も発話入力の変化を受け取ります。比較動画では通常から表情を立ち上げて戻しながら、まばたきと口の開閉の合成入力を重ねています。

VTube StudioではZIP内の `kurumi-illustration-v13` フォルダーを `Live2DModels` に置きます。 `Rig Smile` などの表情を一つずつ使用し、`Rig Neutral` で表情を解除できます。ホットキーのフェードは0.24秒に設定しました。表情の合成方式は [VTube Studio公式マニュアル](https://github.com/DenchiSoft/VTubeStudio/wiki/Expressions-(a.k.a.-Stickers-or-Emotes)#expression-parameter-modes) を参照してください。

## 検証と残りの作業

Cubism Core 6.0.513で表情6種、強度11段階、顔の左右角−8°・0°・+8°、3段階の開口を組み合わせた594条件を検証しました。閉眼入力と開口の反映を確認しました。通常の初期表示と全身動作原画14姿勢は、同一条件で描画したv12と画素単位で一致しました。

原画との比較では、笑いの口の大きさと得意げ・困り顔の眉の見え方に差が残っています。Mac版VTube Studioでの読み込み、フェード時間、カメラ・マイク追従は未確認です。頭の左右向き、あいさつ・紹介の手、おじぎの中間フレームは後続の確認項目です。

Cubism Editor 5.3とJava 21を用意し、同じ `development` 内にv12のCMO3とランタイムを置いた状態で `python3 source/build.py` を実行すると、v13の編集ファイルとZIPを再生成できます。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。[利用条件とクレジット](../illustration-fullbody-history-license.md)

# 瀬尾凪 全身原画v3 表情・追従 v150

[v149](../nagi-fullbody-new-art-v3-tracking-v149/)を保全し、「あいさつ」の戻りで待機に戻る途中で袖地に残った線を整えた開発版。

[原画と修正前後の拡大比較](preview/return-sleeve-comparison.jpg) · [波音リツ音声付き通し比較（左 v149、右 v150）](preview/v149-v150-wave-ritsu.mp4) · [SDK 5.0ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v150.model3.json) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v150-VTS.zip)

## 調整

2.300秒と2.500秒の原画、および2.333〜2.433秒の描画を照合した。2.333秒では袖が髪の前を通る途中の輪郭が見え、2.367〜2.400秒では袖地の内側に離れた暗い点が残る。袖と髪の外形を保ち、袖地の内側に残った点の色を調整した。[補正コマ](preview/edits.json)

## 検証

Cubism Coreで567コマを比較した。変更は2.367秒と2.400秒の2コマの袖地に収まった。点の中心の赤成分は8ビット階調で2.367秒が157から172、2.400秒が203から209になった。既に調整した線の明暗差と、1.867秒、1.900秒、2.500秒の描画はv149と一致した。2.333秒から2.367秒にかけての輪郭の変化は、袖と髪の重なりとして残した。[袖地の測定値](preview/return-sleeve-verification.json)

比較動画は同じ画角と波音リツの採用音声を使用し、待機へ戻るまでの3.50秒を収録した。[描画と音声の照合結果](preview/verification.json)

## Windows版VTube Studioでの再生確認

VTube Studio 1.35.10でv149とv150を同じ位置と倍率に揃え、通常表示と袖の拡大表示で「あいさつ」を再生した。4回とも動作用パラメーターが0から72まで進み、待機の0に戻った。映像では待機に戻る途中の袖と髪の重なりを確認した。袖地の暗い点の差は通常表示では小さく、原画との拡大比較で確認しやすい。[VTube Studioでの通し比較（無音）](preview/v149-v150-vtube-studio-wave.mp4) · [2.37秒付近の比較](preview/vtube-studio-wave-2367.jpg) · [再生記録](preview/vtube-studio-wave-verification.json)

映像は通常と拡大のそれぞれで、v150の再生開始位置を腕の見え方に合わせて一定のコマ数だけ揃えた。表示時刻は目安。実カメラ・実マイクの追従はこの確認の対象外。

## 「説明」の原画比較

[全区間の比較と残差の記録](explain-audit/)に、原画v3「説明01〜04」と時刻指定原画の重ね合わせ、切り替え前後の画像、Cubism Coreでの通し比較動画を掲載した。

## 再生成

1. [v149の再生成手順](../nagi-fullbody-new-art-v3-tracking-v149/#再生成)で編集用素材、ランタイム、`compare/continuity-v149.rgb` とCSVを用意する。
2. `python source/prepare_v150.py <v149作業先> <v150作業先> <v150成果物先>` を実行する。
3. [共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v150作業先>` と `-Javac <javac.exe>` を渡す。
4. `python source/verify_v150.py <v149/runtime> <v149作業先> <v150作業先> <v150成果物先> <承認済みWAV> <Cubismのapp>` でランタイム、ZIP、動画を生成する。
5. `python source/compare_return_sleeve.py <v149作業先> <v150作業先> <位置合わせ済みF084のPNG> <位置合わせ済みF090のPNG> <v150成果物先/preview>` で拡大比較を生成する。

映像・原画は瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。音声は **VOICEVOX:波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用されます。

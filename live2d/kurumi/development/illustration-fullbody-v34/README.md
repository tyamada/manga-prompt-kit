# 三輪くるみ 全身原画版 v34

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

v33（`cb51a68`）を基準に、おじぎの腰帯とスカートのひだをつなぎ直した開発版です。

おじぎ用の上半身と同じ4枚の全身原画から、腰帯の下へ伸びるひだを切り出しました。切り出したひだは上半身のキーフォームに追従し、下端の透明度を徐々に下げて既存のスカートになじませています。前傾から標準姿勢に戻るまで、既存の `Bow` ホットキーで確認できます。

- [全身の比較動画](preview/kurumi-v34-bow-pleats-comparison.mp4)
- [原画・v33・v34の腰の比較](verification/deep-bow-pleats.png)
- [Cubism Core検証結果](verification/core-check.json)
- VTube Studio用モデル（SDK 5.0）
- Cubism Editor用CMO3

VTube Studio実機での再生は未確認です。Cubism Editor 5.3、Java 21、PillowとNumPyを用意し、`source/build.py` を実行すると再生成できます。

『ためし部』三輪くるみのキャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](../illustration-fullbody-history-license.md)

Cubism Coreで24 fpsの全83コマを描画しました。腰の中央5列で背景が見えるコマは0、開始・終了の標準姿勢と靴の頂点はv33と一致しました。深い礼の1.70秒で腰帯の下に出ていた横線が消え、ひだは腰から縦に続いて見えます。スカート中ほどでは原画と既存スカートのひだが薄く重なります。

# 瀬尾凪 全身原画v3 表情・追従試作v6

[試作v5](../nagi-fullbody-new-art-v3-tracking-v5/)を保全し、「あいさつ」の腕を修正しました。[全体比較](../nagi-fullbody-new-art-v3-tracking-v5-art-audit/)で差が見つかった0.97秒付近と、2.00秒の手の輪郭を対象にしています。

- [原画02・v5・v6と、原画02とv6の重ね合わせ](preview/wave-02-source-overlay.png)
- [腕の上げ始めから待機復帰までの比較動画](preview/wave-v5-v6-full-run.mp4)
- [2.00秒前後の手と袖口の拡大比較](preview/wave-return-hand-comparison.png)
- [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v6.model3.json)

## 修正と確認

0.97秒で [原画02](../nagi-fullbody-new-art-v3/art/wave-02.png) の手首と前腕袖を使い、ひじから手首が腰の方へ下がる姿勢に合わせました。前後の区間は、肩・ひじ・手首の位置をつないで腕が上がるまでの軌道を調整しました。

2.00秒の戻りは、前後の手を袖口の位置に揃え、輪郭を一つの形として補間しました。4動作のモーションファイルはv5と一致しています。Cubism Coreで82フレームを描画し、最後は開始時と同じ待機画に戻ることを確認しました。0.97秒の腕周辺のシルエット重なり率は64.31%から95.79%になりました。腕を上げ切る途中の前腕のしわと指先の描線には差が残っています。[Cubism Coreの検証記録](preview/wave-v6-verification.json)

## 再生成

1. `source/prepare_v6.py <v5中間出力> <v6作業先>` で「あいさつ」の一部の作画を更新します。
2. `source/build.ps1 -BuildDirectory <v6作業先> -Javac <javac> -CubismApp <Cubismのapp>` で編集原本とランタイムを生成します。
3. `source/verify_v6.py <v6作業先> <Cubismのapp>` で比較画像と通し動画を生成します。

編集用CMO3は作業先に保存しています。動画は無音です。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

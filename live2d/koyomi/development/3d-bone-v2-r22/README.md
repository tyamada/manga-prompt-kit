# 小坂こよみ 3Dボーンv2 全パーツ再制作版 r22

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS) · [固定版の照合表](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/3d-bone-v2-r22/SHA256SUMS)（33件削除直前の版専用）

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22) · [制作時の配置を復元する手順](../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

[実行用ZIP](koyomi-bone-v2-rebuilt-r22.zip) ／ [全身紹介・構造比較の動画2本と公開記録](introduction/README.md) ／ [移行前のSHA-256](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/3d-bone-v2-r22/SHA256SUMS)

[実行モデル](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22/koyomi-bone-v2-rebuilt-r22.model3.json) ／ [編集用](koyomi-bone-v2-rebuilt-r22.cmo3) ／ [PSD](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22.psd) ／ [モデル構成](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-tree.csv)

[原画と片手の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-art.png) ／ [お礼・説明・動作集など](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-art-both.png) ／ [r21とr22の5分の1倍速比較](r22-comparison.mp4) ／ [抜粋](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-preview.png) ／ [代表姿勢](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-poses.png)

## 手の形の切り替え

r21の口と指の単独表示を維持。原画から作った手を手首で位置合わせし、前後の指の線と輪郭が近づくように、切り替えの両側でメッシュを変形した。指の開きと曲げ方、変形の速さを姿勢別に調整した。手振りと自己紹介（収録用を含む）の19件では、隣の原画までに変形する時間を確保するため切り替え時刻も変更した。例えば手振りの0.220秒と0.255秒の間では、0.250秒から0.2375秒に移した。時刻はファイル冒頭の0.4秒を除く。

- [原画時刻の左右の手670件](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-hands.csv)はr21の測定結果と一致。原画との寸法差は従来どおり残る。
- [8動作の切り替え161件](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-slow.csv)のうち154件で下記の両指標が低下。残る7件は自己紹介の0.4667秒・0.550秒・4.362秒（通常版と収録用）と指立ての1.524秒で、r21の形とタイミングを維持した。
- [切り替え前後の2737時点](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-opacity.csv)で同じ手の複数姿勢の同時表示、半透明、全消失は各0件。[腕と手の483時点](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-contact.csv)で主輪郭から離れた領域は最大2画素。
- [11動作3392時点](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-core.csv)と顔の162条件で[三角形の反転](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-audit.csv)なし。[調整対象以外の表示頂点](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/r22-regression.csv)の差は0画素。

各版の切り替えを中心に、手首を固定して手だけを描画。前後約21ミリ秒で1/240秒ごとのRGB絶対差の最大値を求め、161件の合計は10.2%減少した。切り替えの1/120秒前と1/120秒後を比べた差の合計は9.7%減少した。数値は手の画像の変化量で、見た目の改善率ではない。手振りの0.28秒付近では手が返る途中に袖口が指の一部を隠す。動作集の3.94秒付近やこぶしを握る場面では低速で指の形の切り替えを判別できる。動画は同一時刻での比較、原画比較表は各版の切り替え時刻に合わせた比較。Cubism Coreの直接再生で検証し、VTube Studio実機と割り込み時のフェードは未確認。

© 2026 こまいろ日和／校内くらし試作部。独自素材は権利を有する範囲でCC BY 4.0。[出典と利用条件](koyomi-bone-v2-rebuilt-r22/LICENSE.md)。低速比較は無音。紹介動画2本の音声（VOICEVOX:春日部つむぎ）は適用対象外です。

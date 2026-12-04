# 三輪くるみ VTube Studio用開発版 v3

[v2](../vts-sdk50-v2-seams/README.md)（`6888e6a`）で残っていた前髪の下の描線と、あご下の淡い縁を補正しました。今回は配布用テクスチャに加え、編集用CMO3の該当レイヤーとテクスチャアトラスにも反映しています。

- [設定付きZIP](kurumi-vts-sdk50-v3-seams.zip)
- [編集用CMO3](source/kurumi-vts-v3.cmo3)
- [v2との比較画像](seam-comparison.jpg)
- [導入手順とパラメータ割り当て](../vts-sdk50-v1/README.md#導入)
- [利用条件](LICENSE.md)

ZIPを展開し、`kurumi-vts-sdk50-v3-seams` フォルダーをVTube Studioの `Live2DModels` に配置します。

保存したCMO3を再読み込みし、SDK 5.0で再書き出ししました。書き出されたテクスチャは修正版と全画素で一致し、MOC3はv2と同一です。Cubism Coreで正面と顔X ±8度、開眼・半目・閉眼、口の開閉、呼吸、体Zを組み合わせた162条件を照合しました。頂点位置、不透明度、テクスチャのアルファと目のクリッピングに差はありません。

MacのSteam版VTube Studio 1.35.10でv3を読み込み、公式APIから表情切替・開閉眼・視線・口の開閉を確認しました。紹介モーションを20秒通しで測定し、終了後にライブ入力へ戻ることも確認しました。[実測結果](verification/vts.json) · [追従CSV](verification/vts-tracking.csv) · [紹介モーションCSV](verification/vts-introduction.csv)

高倍率では前髪の境界や襟・肩に薄い線が一部見えます。実際のカメラ・マイクでの追従は未確認です。初回表示で頭が画面外に出る場合は、VTube Studioで表示倍率と位置を調整してください。

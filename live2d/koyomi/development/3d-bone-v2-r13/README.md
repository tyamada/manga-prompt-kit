# 小坂こよみ 3Dボーンv2 全パーツ再制作版 r13

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS) · [固定版の照合表](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/3d-bone-v2-r13/SHA256SUMS)（33件削除直前の版専用）

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13) · [制作時の配置を復元する手順](../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

Mac版VTube Studio 1.35.10で確認した開発版。おじぎの終盤に袖のしわが逆戻りする現象を修正した。

[実機確認済みZIP](koyomi-bone-v2-rebuilt-r13-VTS-tail.zip) ／ [実行モデル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13) ／ [実機確認記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/native-r13/README.md) ／ [測定データ](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/native-r13/native.json) ／ [Cubism Core検査](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/native-r13/core.csv)

ZIPを展開し、中の koyomi-bone-v2-rebuilt-r13 フォルダーをVTube StudioのLive2DModelsに配置する。既存のr13と同じモデルIDを使用するため、重複導入は避ける。元のr13を導入済みの場合はバックアップを取り、[おじぎのモーション](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/native-r13/gesture-thanks.motion3.json)だけを同名ファイルと入れ替えられる。このディレクトリのZIPと実行モデルはどちらも調整済み。

おじぎは冒頭0.4秒、動き2.1秒、末尾の待機0.5秒。末尾の待機により動きが終わってからフェードする。実機試験ではしわの番号が130まで進んで待機状態に復帰した。動作割り込み、実カメラ・マイク、高解像度配信は未検証。

[編集モデル](koyomi-bone-v2-rebuilt-r13.cmo3) ／ [レイヤー原稿](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13.psd) ／ [パーツ階層](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r13/tree.csv) ／ [移行前のSHA-256](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/3d-bone-v2-r13/SHA256SUMS)

© 2026 こまいろ日和／校内くらし試作部。独自素材の権利を有する範囲でCC BY 4.0。[出典・利用条件](koyomi-bone-v2-rebuilt-r13/LICENSE.md)。音声は含まない。

# 小坂こよみ 3Dボーンv2 全パーツ再制作版 r13

Mac版VTube Studio 1.35.10で確認した開発版。おじぎの終盤に袖のしわが逆戻りする現象を修正した。

[実機確認済みZIP](koyomi-bone-v2-rebuilt-r13-VTS-tail.zip) ／ [実行モデル](koyomi-bone-v2-rebuilt-r13/) ／ [実機確認記録](native-r13/README.md) ／ [測定データ](native-r13/native.json) ／ [Cubism Core検査](native-r13/core.csv)

ZIPを展開し、中の koyomi-bone-v2-rebuilt-r13 フォルダーをVTube StudioのLive2DModelsに配置する。既存のr13と同じモデルIDを使用するため、重複導入は避ける。元のr13を導入済みの場合はバックアップを取り、[おじぎのモーション](native-r13/gesture-thanks.motion3.json)だけを同名ファイルと入れ替えられる。このディレクトリのZIPと実行モデルはどちらも調整済み。

おじぎは冒頭0.4秒、動き2.1秒、末尾の待機0.5秒。末尾の待機により動きが終わってからフェードする。実機試験ではしわの番号が130まで進んで待機状態に復帰した。動作割り込み、実カメラ・マイク、高解像度配信は未検証。

[編集モデル](koyomi-bone-v2-rebuilt-r13.cmo3) ／ [レイヤー原稿](koyomi-bone-v2-rebuilt-r13.psd) ／ [パーツ階層](tree.csv) ／ [SHA-256](SHA256SUMS)

© 2026 こまいろ日和／校内くらし試作部。独自素材の権利を有する範囲でCC BY 4.0。[出典・利用条件](koyomi-bone-v2-rebuilt-r13/LICENSE.md)。音声は含まない。

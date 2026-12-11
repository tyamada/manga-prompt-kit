# 三輪くるみ Live2D 原画修正版 6表情（開発版）

[原画修正版v1](../README.md)をもとに、通常・笑顔・笑い・得意げ・驚き・困り顔を追加した開発版です。左右の眉、左右のまぶた、口を個別の顔パーツとしてキーフォームに設定し、通常から中間形状を経て切り替えます。既存の手振り・指差し・紹介・おじぎを収録しています。

## 配布ファイル

- [VTube Studio用モデル（SDK 5.0、ZIP）](kurumi-art-expressions-v1-vts-sdk50.zip)
- [Cubism編集原本（CMO3、ZIP）](kurumi-art-expressions-v1-cmo3.zip)
- [再生成用ソースと原画（ZIP）](kurumi-art-expressions-v1-source.zip)
- [配布ファイルのSHA-256](SHA256SUMS)

VTube Studio用ZIPを展開し、`kurumi-art-expressions-v1` フォルダーを `Live2DModels` に入れます。表情の画面ボタンは1から6です。別の表情を選ぶ前に「通常」で現在の表情を解除します。開眼入力には表情の倍率を掛け、発話入力には笑顔・笑い・驚きの開口量を加算します。

## 実機での確認範囲

2026年12月11日（JST）、Mac版VTube Studio 1.35.10で6表情の表示と、各表情の解除後に通常顔へ戻ることを確認しました。同梱のVTube Studio用ZIPは、その実機確認時のZIPと同一です。表情を表示したままの実カメラによるまばたきと、実マイクによる発話追従は後日の確認項目です。 [実機確認の制作履歴](../../illustration-fullbody-history.md#art-revision-six-expressions-vts-check)

## 再生成

ソースZIPには、修正済みの6表情の原画、モデル生成用の入力素材、ビルドスクリプトを収録しています。macOS、Cubism Editor 5.3、Java 21、Python 3、Pillow、OpenCV、NumPyを用意し、展開したフォルダーで `./build.sh` を実行します。編集原本は `build/model/`、VTube Studio用モデルは `build/runtime/` に生成されます。

キャラクターと原画は、こまいろ日和 / Komairo Hiyori。出典と利用条件は各ZIP内および [利用条件](../input/v1/LICENSE.md) を参照してください。

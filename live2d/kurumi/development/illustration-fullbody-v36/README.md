# 三輪くるみ 全身原画版 v36

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

v35（`a9300d6`）を基準に、おじぎの入りと戻りで袖と腕が急に移動する箇所を修正した開発版です。

浅いおじぎの腕の切り替え位置を標準姿勢の袖口・手首に寄せ、既存原画のメッシュに中間キーを設けました。前傾に合わせて腕を内側へ移し、戻りで標準姿勢に近づけます。

Cubism Coreで24 fpsの83コマを比較しました。832×1760 pxで肌色領域の中心を追跡すると、隣接コマの最大移動量は前傾の入りで130.2 pxから29.5 px、戻りで130.4 pxから32.6 pxになりました。開始・終了の標準姿勢と全コマの靴の頂点はv35と一致しました。腰中央と左右太もも中央の検査位置の背景色は0 pxでした。

VTube Studioアプリへのモデル追加とローカルAPI接続が環境の制限でできなかったため、実機での連続再生は未確認です。

- [修正前後の拡大比較](verification/bow-arm-closeup.png)
- [全身比較動画](preview/kurumi-v36-bow-entry-comparison.mp4)
- [検証結果](verification/core-check.json)
- VTube Studio用モデル
- Cubism Editor用CMO3

Cubism Editor 5.3とJava 21を用意し、`source/build.py` を実行するとv35の編集データから再生成できます。『ためし部』三輪くるみのキャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](../illustration-fullbody-history-license.md)

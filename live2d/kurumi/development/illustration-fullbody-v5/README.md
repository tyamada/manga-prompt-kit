# 三輪くるみ 全身原画版 v5（開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

基準は[全身原画版 v4](../illustration-fullbody-v4/README.md)（`056f2e0ffb188b16c339f55b511b3ebf4be5ac9b`）です。左右4姿勢の原画を、頭頂から胸元のリボンまでの距離と、リボンの中心位置を使って再配置しました。顔・前髪と横髪・後ろ髪を、襟と同じ胴体ワープデフォーマに接続しました。

## 確認結果

Cubism Coreで正面と左右4姿勢を同じ画角で比較しました。髪を含む頭部の見かけの横幅は、正面に対する最大差が約23%から約10%になりました。胴体Zを+8°にした際、頭部メッシュは最大63〜68 px、襟は最大62 px動きました。寸法はモデルのキャンバス上の値です。通常の顔追従・まばたき・口パクを重ねた入力、おじぎ、右腕の代表ポーズでは、元のメッシュ位置と一致しました。v4のモーションと表情ファイルを引き継いでいます。

左右向きは個別の原画を段階的に切り替える方式です。描き分けによる輪郭差は残ります。原画表示中の表情は描かれた目と口で、通常のライブ入力には既存の顔リグを使います。

| 成果物 | 内容 |
| --- | --- |
| [修正前後の比較動画](preview/kurumi-v5-yaw-comparison.mp4) | 最初は胴を正面に固定。約6秒から胴体Zを動かして比較 |
| [静止画比較](verification/yaw-v4-v5-comparison.jpg) · [計測結果](verification/yaw-alignment.json) | 左右4姿勢、正面、および胴の傾きへの追従 |
| 編集用CMO3 · 分割PSD | 修正データ |
| 導入用ZIP · model3.json | Cubism SDK 5.0ランタイム |
| 配置表 · 原画対応表 | 原画の位置と縮尺 |
| [おじぎ検証](verification/core-check.json) · [利用条件](../illustration-fullbody-history-license.md) | 足元・待機時の顔リグとクレジット |

VTube Studioに導入する際はZIPを展開し、`kurumi-illustration-v5` を Live2DModels フォルダーに置きます。`Head Turn` で左右向き、`Bow` でおじぎ、`Illustration Introduction` で紹介モーションを再生できます。

MacのSteam版VTube Studio 1.35.10で読み込み、3つのモーションを通し再生しました。[再生検証](verification/native-check.json) · [パラメータの取得結果](verification/native-playback.csv)

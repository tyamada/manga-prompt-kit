# 瀬尾凪 原画v3「お礼」モーション試作 v1

[現行の新規全身モデルv1](../nagi-fullbody-new-art-v1/)を保全し、[原画v3](../nagi-fullbody-new-art-v3/)の「お礼」から独立したモーション試作を作成しました。待機と「お礼01〜04」は、原画v3の脚と裾をそのままキー姿勢に使用しています。

- [修正前後の通し動画（無音・同じ画角）](preview/bow-before-after.mp4)
- [1.00秒と2.13秒の前後を拡大した比較](preview/bow-detail-frames.png)
- [待機と4姿勢の裾・脚を原画と比べた画像](preview/bow-hem-art-comparison.png)
- [編集用モデル（CMO3）](nagi-fullbody-new-art-v3-bow-rig-v1.cmo3) · [アニメーション（CAN3）](nagi-fullbody-new-art-v3-bow-rig-v1.can3)
- [ランタイム入口（model3.json）](runtime/nagi-fullbody-new-art-v3-bow-rig-v1.model3.json) · [検証値](preview/bow-verification.json)

## 修正と確認

| 箇所 | 修正と確認結果 |
| --- | --- |
| 待機・お礼01〜04 | 太ももが裾から見え始める高さは、原画と修正後の全5姿勢で一致。共通画角で、待機はY636からY542、最深部のお礼03はY623からY546。 |
| 0.97〜1.03秒 | 目元と襟の位置を原画の描線で合わせ、開いた目と閉じたまぶたの描線を同時に出さないようにしました。1.00秒では開いた目、1.03秒では閉じた目の輪郭が見えます。 |
| 2.10〜2.17秒 | 左右それぞれの前腕袖・袖口と手を手首の軌道に沿ってつなぎ、手や袖口の輪郭が二重に出ないことを確認しました。戻す途中で、前腕袖の陰影にはわずかに切り替わりが残ります。 |
| 通し再生 | 30fpsで作った81コマを、Cubism Coreで0.00〜2.67秒まで60fpsで描画。各サンプルで表示する全身作画は1枚で、靴底の基準線はY920。終了画面は開始時の待機とピクセル単位で一致しました。 |

この試作は「お礼」の固定モーション用です。CMO3では各コマが1枚の全身作画として編集できます。CAN3とCMO3を同じ場所に置いて開きます。Cubism Coreでの描画とCAN3の再読込を確認しました。Cubism Editorの画面上での再生、VTube Studio、実入力による顔追従や口パク、音声同期は未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。新しい作業フォルダーを指定して次を実行します。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` で編集用データとCore用データを生成します。
2. `python source/compare_bow.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` でランタイムと比較資料を生成します。
3. 作業フォルダーに出力された同名のCMO3とCAN3を、このフォルダーに置きます。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

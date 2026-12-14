# 瀬尾凪 全身原画v3 表情・追従試作v13

[試作v12](../nagi-fullbody-new-art-v3-tracking-v12/)を基準に、既存の5方向の間に −12°、−4°、＋4°、＋12°の新規原画を描きました。モデルIDはv13専用です。

- [中間原画・下塗り・仮分割の一覧](preview/v13-intermediate-art-and-parts.jpg) · [新規原画](art/painted/) · [位置合わせ後](art/registered/) · [透過PNG](art/parts/)
- [原画とv13の重ね合わせ](preview/v13-nine-direction-original-overlay.jpg) · [6表情×9方向](preview/v13-six-expression-nine-directions.jpg) · [v12とv13の同じ画角での左右往復](preview/v12-v13-six-expression-turns.mp4)
- [対応点](art/landmarks.json) · [切り替え直前・直後の画像](preview/v13-source-handoffs.jpg) · [検証結果](preview/v13-verification.json) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v13.model3.json)

## 原画とリグ

中間原画4枚を、両目・眉・鼻・口・顎、6つの高さでの髪の外縁、襟・リボンの対応点で登録しました。仮分割は後ろ髪、顔・耳・首、前髪、手前と奥の目・眉、閉じ口です。目、眉、口の描線を消した下塗りも同梱しています。採用原画に髪留めはありません。

各原画の間で同じ対応点へ向かうワープデフォーマを組み、位置合わせした顔へ独立した目・眉・口のパーツを重ねています。待機時の胴体と襟は共通待機原画を使います。頭部と前髪の表示は同じ1枚の原画に揃え、角度が切り替わる付近だけ、隣接原画の髪と肌の色・明暗に寄せた素材を表示します。手振り・説明・おじぎ・重心移動の作画フレームはv12を引き継いでいます。中間原画の部品別PNGは仮分割と再編集用です。

6表情は通常顔、少し考える、静かに驚く、安心して笑う、微笑む、少し困るです。最後の2つは今回の試作用のプリセットです。

## 確認範囲

Cubism Coreで、6表情を維持して `0° → −16° → 0° → ＋16° → 0°` を再生しました。まばたき、視線、開口を重ねた比較と、同じ入力に戻したときの正面の比較を行い、どちらも各表情の正面復帰2回が開始時の描画と画素単位で一致しました。角度の切り替え前後と可動範囲の2178条件で、待機中の頭部と前髪が同じ原画1枚ずつ表示されることも確認しました。比較の口パクは入力値で駆動しています。比較画面の262行目から下では、角度や表情を変えても胴体の描画が画素単位で一致しました。

切り替え前後の拡大では、特に＋9.75°で前髪の束と耳周りの描線に差が残ります。差分画像と測定値を保存しました。

Mac版VTube Studioでの読み込み・描画・キー操作は未確認です。このチャットから操作できるデスクトップはWindowsです。Mac用の確認ZIPはSDK 5.0形式で、F1〜F6に各表情、F7に左右往復の確認モーションを設定しています。1表情ずつ切り替え、原点・左右端・原点復帰を比較します。通常顔の確認では、ほかの表情をすべて解除します。

## 再生成

1. [v12の再生成手順](../nagi-fullbody-new-art-v3-tracking-v12/#再生成)でv12の作業フォルダーを準備します。
2. `python source/prepare_turn_art.py --work <v13作業先> --baseline <v12作業先>` で登録原画・仮分割・下塗り・対応点とモデル入力を保存します。描き起こした原寸画像は `art/painted/`、生成プロンプトは `source/illustration-prompts.json` にあります。
3. `python source/rig_turn.py <v12作業先>/TrackingModel.java <v13作業先>/TrackingModel.java` でv13の生成用Javaを作ります。
4. `source/build.ps1 -BuildDirectory <v13作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とSDK 5.0ランタイムを書き出します。
5. `python source/verify_turn.py <v13作業先> <Cubismのapp>` でランタイムを保存し、比較・検証とMac確認用ZIPを再生成します。編集用CMO3と確認用ZIPは作業フォルダーに保存します。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)
中間4方向の描き起こしには画像生成を使用しています。

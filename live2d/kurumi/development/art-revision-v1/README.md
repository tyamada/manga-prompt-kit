# 三輪くるみ Live2D 原画修正版v1

[全身原画版v1](../illustration-fullbody-v1/README.md)の待機原画を基準に、手振り・指差し・紹介・おじぎの原画の輪郭を揃え、Live2Dモデルを作り直しました。姿勢間にメッシュ補間を入れ、指差しでは袖口と前腕を一緒に変形し、おじぎでは立ち上がる途中から裾幅を待機姿勢に近づけています。

## モデル

- [VTube Studio用 ZIP（SDK 5.0）](artifacts/kurumi-art-revision-v1-vts-sdk50.zip)を展開し、`kurumi-art-revision-cuff-hem` フォルダーを `Live2DModels` に入れます。比較時に使ったモデルの内部名とIDで読み込まれます。
- [Cubism編集用 ZIP（CMO3）](artifacts/kurumi-art-revision-v1-cmo3.zip)には編集用モデルと利用条件が入っています。

## VTube Studioでの確認

2026年12月11日、macOSのVTube Studio 1.35.10で指差しとおじぎを再生し、両方が終了後に待機へ戻ることを確認しました。比較画像の上段は直前の修正版、下段はv1です。手振りと紹介も収録しており、この最終版ではCubism Coreで終了時の待機復帰を確認しました。カメラ・マイクへの実機追従は未確認です。

- [指差しの実機比較](preview/point-before-after.png)。腕を下ろす途中で、袖口付近に細い輪郭の乱れが一瞬残ります。
- [おじぎの実機比較](preview/bow-before-after.png)。立ち上がる途中で、スカートに薄い横の継ぎ目が見えます。

[6表情版の実機確認と後日の追従確認項目](../illustration-fullbody-history.md#art-revision-six-expressions-vts-check)

## 制作素材と再生成

`input/` に、輪郭を調整した原画、全身原画版v1の関節座標と指差し補間に使用した腕素材、モーションと入力設定の基になったファイルを収録しています。macOS、Cubism Editor 5.3、Java 21、Python 3とPillow・OpenCV・NumPyを用意し、`./build.sh` を実行すると `build/model/` にCMO3、`build/runtime/` に実行用モデルが出力されます。

キャラクターと採用原画は、こまいろ日和 / Komairo Hiyori。出典と利用条件は [LICENSE.md](input/v1/LICENSE.md) を参照してください。

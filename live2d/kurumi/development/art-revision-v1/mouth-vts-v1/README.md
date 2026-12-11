# 三輪くるみ Live2D 原画修正版・口元修正版 v1

音声入り紹介動画で調整した口形を、VTube Studio用の原画修正版に移した開発版です。通常の待機と顔の左右向き、手振り・指差し・紹介の通常顔、おじぎ、左右の重心移動で口元を調整しました。閉じ口は待機原画、開き口は笑顔と笑いの原画を参照しています。上唇と口角の描線を整え、顔の横方向に原画換算で約1.5 px補正しています。

待機時の通常顔と、おじぎ・左右の重心移動では、顔の向きや姿勢に追従する5段階の口形を使います。最も深いおじぎでは髪が口元を覆います。ガッツポーズと笑顔のあいさつでは従来どおり原画に描かれた表情を表示します。

## VTube Studioで読み込む

[設定付きモデルZIP](kurumi-art-mouth-vts-v1-sdk50.zip) · [再生成用ソースZIP](kurumi-art-mouth-vts-v1-source.zip) · [SHA-256](SHA256SUMS)

設定付きZIPを展開し、`kurumi-art-mouth-vts-v1` フォルダーをVTube Studioの `Live2DModels` に配置してください。モデルはSDK 5.0形式です。口の開閉はVTube Studioの `VoiceVolumePlusMouthOpen` を `ParamMouthOpenY` に割り当てています。

- 画面ボタン1〜6で表情、7で顔の左右向き、8またはF6でガッツポーズを呼び出せます。
- F7で左右の重心移動、F8で笑顔のあいさつを再生できます。おじぎはモデル設定の `Bow` から呼び出せます。

## 確認と紹介動画

[口開閉の比較画像](mouth-input-check.png) · [Cubism Core検証結果](verification.json)

Cubism Coreで、通常顔、顔の右向き、おじぎの入りと戻り、左右の重心移動の各姿勢に口開閉値を入れて描画を比較しました。おじぎ・重心移動のモーションに口開閉のカーブがなく、動作終了後に待機姿勢と同じ画像に戻ることも確認しました。VTube Studioの実マイクとカメラによる追従は未確認です。

[公開中の音声入り動作紹介（YouTube）](https://youtu.be/B9i5WSX_iX0)

## 再生成

ソースZIPを展開してください。macOS、Cubism Editor 5.3、Java 21、Python 3、NumPy、Pillow、OpenCVで `./build.sh` を実行すると、`build/runtime/kurumi-art-mouth-vts-v1` と `build/model/kurumi-art-mouth-vts-v1.cmo3` が生成されます。

```sh
python3 source/verify_mouth.py build/runtime/kurumi-art-mouth-vts-v1 verification
```

キャラクターと採用原画は、こまいろ日和 / Komairo Hiyori。利用条件は同梱の `LICENSE.md`（ソースでは `input/v1/LICENSE.md`）をご覧ください。

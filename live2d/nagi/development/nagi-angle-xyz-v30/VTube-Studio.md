# 瀬尾凪 v30 の VTube Studio 導入手順

1. ZIPを展開し、`nagi-v30-sdk50` フォルダーを一式でVTube Studioの `Live2DModels` に入れます。アプリで `nagi-v30-sdk50` を選び、自動セットアップを実行します。
2. モデルの設定で、口の開閉は `MouthOpen → ParamMouthOpenY`、笑顔は `MouthSmile → ParamMouthSmile`（出力範囲0〜1）にします。自動セットアップが作成した笑顔の行で出力が `ParamMouthForm` になっていれば、`ParamMouthSmile` に変更します。凪の `ParamMouthForm` は口幅です。顔の向き、左右の瞬き、視線には自動セットアップの割り当てが使えます。
3. 自己紹介の微笑みを再生する場合は、`greeting-smile.motion3.json` をVTube Studioの「アニメーションを再生」のホットキーから選びます。これは自己紹介の口パク・顔角度・視線を含む約13秒のモーションです。ライブで顔を追従させるときは、待機アニメーションに設定せずに使います。

[公式の読み込み案内](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models) · [公式のパラメータ・ホットキー設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings)

このZIPは開発版v30のSDK 5.0ランタイムと自己紹介モーションです。Steam版 VTube Studio 1.35.10で読み込み、API入力で正面と左右斜めの微笑み・口の開閉・まばたき・視線を確認しました。カメラやマイクを使う確認はこれからです。[比較動画と確認結果](https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/nagi/development/nagi-angle-xyz-v30)

モデル、テクスチャ、モーションはCC BY 4.0です。詳しくは同梱の `LICENSE.md` を参照してください。比較動画の音声は **VOICEVOX:波音リツ** です。

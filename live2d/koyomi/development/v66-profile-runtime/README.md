# 小坂こよみ v66 分割頭部の実行用試作

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v66-profile-runtime/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v65.model3.json` を開いてください。

[編集用CMO3](koyomi-v66-editor.cmo3) · [実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v66-profile-runtime/runtime/koyomi-v65.model3.json) · [6状態の比較画像](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v66-profile-runtime/runtime-check.jpg) · [Coreの確認結果](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v66-profile-runtime/runtime-check.json)

v65から分割頭部3枚の描画順を499に調整し、Cubismでテクスチャアトラスに配置して書き出した。実行用ファイル名にはCubismで書き出した際の名前を使用している。

Cubism Coreで正面・右45度・中間・右80度を評価した。分割頭部は中間向きで表示され、他の3つの向きでは消える。中間向きでは分割パーツが目と口の後ろに描画され、襟の逆クリッピングが有効。閉眼と開口を静止状態で確認した。

中間向きと右80度の輪郭の差、あごから首の仕上げ、連続動作と6表情、採用音声Iとの同期は引き続き検証が必要。この試作には音声と表情・モーション設定を同梱していない。独自素材は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md)。

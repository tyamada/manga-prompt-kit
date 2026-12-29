# 小坂こよみ v67 呼吸対応

再生するには、新公開元の[実行モデル一式](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v67-breathing/runtime)をフォルダー構成を保ったまま取得し、`koyomi-v67.model3.json` を開いてください。

[編集用CMO3](koyomi-v67.cmo3) · [実行用モデル](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v67-breathing/runtime/koyomi-v67.model3.json) · [呼吸モーション](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v67-breathing/runtime/breathing.motion3.json) · [比較画像](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/v67-breathing/breathing-check.jpg)

v66に `ParamBreath`（0〜1、既定値0）を追加した。吸気でカーディガンの胴がわずかに持ち上がる。実行用モデルを読み込み、`Breathing` グループの1本目を再生するか、`ParamBreath` をアプリから駆動する。同梱モーションは4秒周期。自動再生や他のモーションとの同時再生は再生アプリ側の設定・実装に従う。

Cubism Coreで正面・右45度・中間向き・右80度、および閉眼・開口・首の傾きの組み合わせを確認した。呼吸0では全メッシュの頂点がv66と一致し、呼吸で変わるのは胴のメッシュのみ（高さ方向に最大8.234ピクセル、原画座標）。テクスチャと物理演算はv66とバイト単位で一致した。Viewerでのループ再生と音声を伴う動作は未確認。

独自素材は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md)。音声は同梱していない。

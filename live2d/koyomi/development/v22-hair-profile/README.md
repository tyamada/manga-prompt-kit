# v22：毛束・横顔の作業データ

**未完成です。実行用モデルの更新ではありません。**

元の髪を固定領域1枚と可動候補6枚に分割し、[7層PSD](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v22-hair-profile/source/hair-seven-layers.psd)をCubismの別名CMO3へ追加しました。新規髪フォルダーは非表示、描画順600、親は「顔の傾き_肩固定」です。旧60_Hair_FrontとHair_Sway_v20は保持しています。両方を同時表示すると二重描画になります。

素材の正面再合成は元の髪と色・透明度が一致しています。動かした際の境界露出は未検証です。固定領域に残る毛先断片、根元と隠れ領域を仕上げてから、メッシュ・個別変形・位相差を設定します。

[横顔の下絵](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v22-hair-profile/reference/profile-drawing-draft.png) は左右45度・80度を想定した**作画候補**です。顔立ちと途中角度・肩と首の接続を追加調整する資料で、既存モデルへの実装はまだありません。髪留めは本人の右側1個を基準にし、単純な左右反転で流用しません。

毛束の再編集には新公開元の[分割PNGと境界SVG](https://github.com/tyamada/koyomi-live2d/tree/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v22-hair-profile/source/hair-parts)を取得し、この版の作業用コピーの `source/hair-parts/` に配置してください。

このPSDは頭部の髪だけの追加用で、全身PSDではありません。全体の[制作計画](https://github.com/tyamada/koyomi-live2d/blob/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/guides/roadmap.md)を参照してください。独自部分は[CC BY 4.0](../../LICENSE.md)。

再インポートする場合は、新公開元から差し替え用PSDを取得し、この版の作業用コピーの `source/` に元の名前で保存してください。Cubism Editorで `koyomi-v22-work.cmo3` を開き、`hair-seven-layers.psd` の差し替え先に `こよみ_毛束7枚_v22_追加用.psd` を選びます。

## 毛束の検証記録

新公開元の[検証記録](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v22-hair-profile/source-check.json)に、7層の範囲、毛束の根元、初期の表示設定を記載しています。復元する場合は、このREADMEと同じ階層に `source-check.json` を保存し、[v22の編集原本](source/koyomi-v22-work.cmo3)を `source/koyomi-v22-work.cmo3` に置いてください。JSONの `native_model` はこの相対パスを参照します。

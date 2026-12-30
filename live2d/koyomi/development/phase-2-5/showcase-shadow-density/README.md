# 「説明・お礼の通し」のおじぎの影の濃さを調整した開発版

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/showcase-shadow-density)から取得できます。実行前に[制作時の配置と依存関係](../../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/check_shadow_density.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/showcase-shadow-density/source/check_shadow_density.py) · [source/refine_shadow_density.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/showcase-shadow-density/source/refine_shadow_density.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

2026年12月14日 JST。下段の影の境目を整えた前版（制作記録 `98d06502`）の比較動画35.36秒に対応する、「説明・お礼の通し」4.35秒のおじぎを調整した。上段・下段それぞれの左右の布地で採用原画と前版の色を測り、影の内側だけに色を加減した。ボタンや布の折り目と影の境目付近への色の影響を抑えた。

| 採用原画との比較 | 前版 | 今回 |
| --- | ---: | ---: |
| 影の内側4か所の輝度中央値の平均差 | 1.25 | 0.22 |
| 胸元の平均輝度差 | 7.29 | 6.82 |
| 左右の下段の影の下端2点の平均位置差 | 1.00 px | 1.00 px |

輝度の尺度は0〜255。影の境目8点のうち7点は前版と同じ位置で、残り1点の差も1 px。最深部で描画の差が出た範囲は登録原画のX=462〜561、Y=550〜641。MOC3と全モーション、影用以外のアトラス39枚は前版と同一。通しの1147時点で、髪・顔・肩・袖を含む全メッシュの位置、不透明度、描画順が一致した。

[採用原画と胸元の拡大比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/showcase-chest-tone-comparison.jpg) · [輝度と境目の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/chest-tone-verification.json)

## Mac版VTube Studioでの確認

前版の実機テイクと同じ画角、同じ採用音声I、同じ動作の順番で修正後を収録した。

比較動画の20.73秒から修正後。最深部は約35.29秒。おじぎの最深部と起き上がりで、影の境目と肩・袖の見え方を同画角でコマ送り確認した。修正後の口の動きは採用音声Iより冒頭1 ms、中盤7 ms、終盤1 ms先行した。切り抜き前後で全映像フレームと音声パケットの時刻が一致し、音声パケットの内容も一致した。連結の丸めは最大0.375 msで、動画側の同期補正は加えていない。

[採用音声I付きの実機比較動画](shadow-density-vts-comparison-voice-i.mp4) · [実機のコマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/shadow-density-native-frames.jpg) · [実機測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/native-verification.json)

## VTube Studio用モデル（SDK 5.0）

[koyomi-phase25-shadow-density フォルダー](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/runtime/koyomi-phase25-shadow-density)を、フォルダーごとVTube Studioの `Live2DModels` に配置する。[モデル設定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/showcase-shadow-density/runtime/koyomi-phase25-shadow-density/koyomi-phase25-shadow-density.model3.json)から参照するMOC3、40枚のテクスチャ、表情、モーションを同梱している。「説明・お礼の通し」で修正したおじぎを確認できる。

`source/` には今回の影の色調整と原画比較のPythonソースを収録。再生成には制作環境のCubism Coreアダプター、前版のランタイムと影補正PNG、登録原画が必要。制作側のコミットは `efa0ebf2`。

映像・比較資料は[既存の利用条件](../../../../koyomi-legacy.md#license)に従い、権利を有する範囲でCC BY 4.0。音声は **VOICEVOX:春日部つむぎ** で、CC BY 4.0の適用範囲外。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)が適用される。単体WAVと全画面録画は含めていない。

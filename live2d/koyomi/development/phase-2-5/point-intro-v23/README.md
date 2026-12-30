# 小坂こよみ 自己紹介の指の線 開発版v23

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23)から取得できます。実行前に[制作時の配置と依存関係](../../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/audit_lowering.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/audit_lowering.py) · [source/compose_point_rise.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/compose_point_rise.py) · [source/install_intro_point.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/install_intro_point.py) · [source/native_closeup.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/native_closeup.py) · [source/package_native.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/package_native.py) · [source/record_intro.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/record_intro.py) · [source/retouch_fingers.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v23/source/retouch_fingers.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

開発版v22（ローカルコミット `d7fb2530`）を基に、指立てをほどく4.483〜4.550秒の5コマを調整した。採用原画28.23秒の曲げた指と28.45秒の緩めた指を参照し、4.500〜4.517秒で二重に見えていた指の内側3本を描き直した。前後コマにも線の向きと太さを配分した。

- [VTube Studio実行モデル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/runtime/koyomi-point-intro-v23) · [model3.json](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/runtime/koyomi-point-intro-v23/koyomi-point-intro-v23.model3.json)
- [指の内側の拡大比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/finger-detail.jpg)
- [Cubism Coreによる袖と手の比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/intro-fingers-frames.jpg) · [測定結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/intro-fingers-measurements.json)

編集した中間絵ではアルファ値を保ち、袖口と手首・指先の輪郭には描画を加えていない。Cubism Coreでは対象コマの腕のシルエットをv22と照合し、240 Hzで右腕の二重表示が出ないことを確認した。対象5コマは腕のシルエットが一致し、右手の肌領域の中心差は最大0.68 pxだった。口パク・表情・まばたきなどの29曲線と、自己紹介以外のモーションはv22と一致した。

## Mac版VTube Studioによる確認

[採用音声I付きのv22・v23比較動画](koyomi-point-intro-v23-vts-comparison-voice-i.mp4) · [実機のコマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/koyomi-point-intro-v23-native-closeup.jpg) · [録画と同期の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v23/native-verification.json)

同じ固定画角とAPI入力で再撮影した。修正後のテイクは約10.87秒から。主な確認箇所は比較動画の約16.0秒。実機のコマ送りでは手首と袖口の接続を確認し、指の細い線は上記の拡大比較で照合した。4.483秒付近の指先の輪郭にはv22由来の薄いにじみが残る。測定した3区間の口パクと音声の差は最大9 msで、動画側で同期補正は行っていない。実カメラ・マイクは使用していない。

## 導入と開発資料

`runtime/koyomi-point-intro-v23` フォルダー一式をVTube Studioの `Live2DModels` に配置し、モデルの「自己紹介」モーションを再生してください。モーションには口パクが含まれます。採用音声I付きの動作は比較動画で確認できます。

この公開版の元になったローカルコミットは `29ccf668` です。追加した中間絵は `art/layers/`、線の制御点は `art/finger-retouch.json` に収録しています。`source/` はv22までの制作環境を参照する差分資料です。実行には同梱ランタイムを使えます。編集原本のCMO3はローカルに保存しています。

## 利用条件

モデル・原画・映像・資料には権利を有する範囲で[既存の利用条件](../../../../koyomi-legacy.md#license)のCC BY 4.0を適用する。音声は **VOICEVOX:春日部つむぎ（採用音声I）**。音声はCC BY 4.0の対象外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)が適用される。単体WAVと全画面録画は収録していない。

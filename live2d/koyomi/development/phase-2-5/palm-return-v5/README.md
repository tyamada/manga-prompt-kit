# 小坂こよみ 手のひら返しから待機への戻り 開発版v5

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5) · [制作時の配置を復元する手順](../../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

2026年12月15日 JST。全身モデルの「説明・お礼の通し」で、手のひらを返してから待機に戻る右腕の動きを調整した。v4の比較動画35.78〜35.80秒前後を中心に、手を下ろしきった後まで確認した。

- [SDK 5.0実行モデル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/runtime/koyomi-animated-refs-v5) · [model3.json](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/runtime/koyomi-animated-refs-v5/koyomi-animated-refs-v5.model3.json)
- [変更した「説明・お礼の通し」のモーション](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/runtime/koyomi-animated-refs-v5/motions/gestures-showcase.motion3.json)
- [採用音声I付きのMac版VTube Studio実機比較動画](koyomi-palm-return-v5-vts-comparison-voice-i.mp4)
- [実機の連続コマ1](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/frame-by-frame/return-frames-01.jpg) · [連続コマ2](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/frame-by-frame/return-frames-02.jpg) · [連続コマ3](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/frame-by-frame/return-frames-03.jpg) · [待機に戻るまで](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/frame-by-frame/return-frames-04.jpg)
- [Cubism Coreによる輪郭の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/core-verification.json) · [実機録画と音声の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/native-verification.json) · [各コマの記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/frame-sequence.json) · [待機に戻る切り替えの記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/palm-return-v5/reset.json)

## 変更と検証

腕を下ろすときにひじが急に開く区間で、肩・ひじ・手首・手のひらの動きと手の絵の切り替えを同じ時間配分で調整した。指先の向きと袖口から手首へのつながりを保ち、待機に戻った後は手の中間絵を経由せずに表示設定をリセットする。

Cubism Coreで隣り合うコマの右袖・手の輪郭変化を測定し、対象前後の最大値が6.24%から5.44%へ下がった。Mac版VTube Studioでは、同じ画角でv4とv5を撮影した。比較動画の約23.34秒からv5。コマ送り資料の時刻はv4の比較動画に換算している。採用音声Iは録画と同時に再生し、動画側で同期補正は加えていない。

## 導入

`runtime/koyomi-animated-refs-v5` フォルダー一式をVTube Studioの `Live2DModels` に配置する。モデルを選び、「説明・お礼の通し」を再生すると変更箇所を確認できる。収録では既存の口パクのモーションと採用音声Iを使用した。

## 利用条件

© 2026 こまいろ日和（Komairo Hiyori）／校内くらし試作部。モデル、テクスチャ、モーション、映像部分、コマ送り資料、文書には、権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用する。作者名・作品名・出典・ライセンスを示し、改変した場合はその旨を明記する。[既存の利用条件](../../../../koyomi-legacy.md#license)

音声は **VOICEVOX:春日部つむぎ（採用音声I）**。動画の音声はCC BY 4.0の適用範囲外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) に従う。単体WAVと全画面録画は収録していない。

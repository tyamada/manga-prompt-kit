# 小坂こよみ 自己紹介 開発版v50

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v50)から取得できます。実行前に[制作時の配置と依存関係](../../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/audit_sleeve_fragments.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v50/source/audit_sleeve_fragments.py) · [source/check_skirt_tail.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v50/source/check_skirt_tail.py) · [source/remove_sleeve_fragments.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/phase-2-5/point-intro-v50/source/remove_sleeve_fragments.py)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

v49（ローカルコミット `50c32beb`）の6.0秒前後を、全身描画と右腕だけの描画で比較した。原因は6.000秒と6.017秒で表示される右腕の絵 `FistArmArt42` と `FistArmArt43` のテクスチャに残っていた、腕本体から離れたコーラル色の画素のかたまりだった。動作中にこの2枚へ切り替わると、かたまりがスカートの前に描画された。

- [VTube Studio用モデル一式](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/runtime/koyomi-point-intro-v50) · [model3.json](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/runtime/koyomi-point-intro-v50/koyomi-point-intro-v50.model3.json)
- [採用音声I付き実機比較動画](koyomi-point-intro-v50-vts-comparison-voice-i.mp4)
- [6.017秒以降の実機コマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/native-skirt-tail.jpg) · [追加測定結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/skirt-tail-results.json)

右腕本体と離れた各1つの領域だけを透明化した。[同時刻のコマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/core-comparison.jpg) · [測定記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/core-measurements.json) · [修正前後の素材](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/art)

1024×1536の右腕の描画で、スカート脇に出る断片の画素は6.000秒で916から0、6.017秒で360から0になった。修正対象の2コマで、右腕本体・こぶしの中心位置・手幅と手首の接続率はv49と一致した。5.950秒の白抜け修正済みの全身描画も画素単位で一致した。MOC3・モーション・表情は同一。

## Mac版VTube Studioの実機比較

両版を同じ入力で、全身が画面の高さの89.6%に収まる画角で録画した。[実機の拡大コマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-native-closeup.jpg)ではv49の5.990秒と6.007秒のコマにコーラル色の断片が見え、v50の対象区間では消えている。コマの時刻は録画から測っているため、上記の同時刻比較の時刻とは差がある。

[採用音声I付き実機比較動画](koyomi-point-intro-v50-vts-comparison-voice-i.mp4)のv50側では対象箇所は約17.31秒。音声パケットと映像時刻を保って連結し、同期補正を行っていない。v50の口パクと音声のずれは測定3区間で最大7 ms。[全身コマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-native-frames.jpg) · [実機測定記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/native-verification.json)

## 6.017秒以降の追加確認

保存済みの同じ画角のMac版VTube Studio録画から、6.020〜9.533秒の全202コマを調べた。6.0秒付近のv49のコーラル色の断片を検出できる条件で、v50のスカート脇に同様の断片は見つからなかった。Cubism Coreでも6.017秒から動作終了の9.550秒まで240 Hz（849点）で照合し、スカート付近に重なる右腕由来のコーラル色の孤立画素はなかった。追加のモデル変更は行わず、5.950秒の白抜け修正・こぶしの軌道・袖口から手首へのつながりを引き継いだ。

[後半の実機コマ送り](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/native-skirt-tail.jpg) · [追加測定結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/phase-2-5/point-intro-v50/skirt-tail-results.json)。既存の[採用音声I付き比較動画](koyomi-point-intro-v50-vts-comparison-voice-i.mp4)では、v50の対象区間は約17.33〜20.86秒。

## VTube Studioへの導入

`runtime/koyomi-point-intro-v50` 一式をVTube Studioの `Live2DModels` に配置する。「自己紹介」モーションには口パクの動きが含まれる。採用音声I付きの再生は、上記の実機比較動画で確認できる。録画時は検証用コピーに同じ合成入力を送り、カメラ・マイクは使用していない。

ランタイムに反映した修正はローカルコミット `e4095e9c`、後半の検証は `cfa3bdad` に基づく。`source/` には修正と検証に使用した差分スクリプトを収録した。再生成はローカルのv49ランタイムと既存のCubism Core検証環境を参照する。配布ランタイムの導入に再生成は不要。

## 利用条件

独自のモデル、テクスチャ、モーション、編集素材、映像部分、文書と検証資料には、権利の存在・保有の範囲で [CC BY 4.0](../../../../koyomi-legacy.md#license) を適用する。

比較動画の **VOICEVOX:春日部つむぎ（採用音声I）** の合成音声はCC BY 4.0の対象外で、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) が適用される。単体WAVと全画面録画は配布ファイルに含めていない。

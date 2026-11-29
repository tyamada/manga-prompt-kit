# 三輪くるみ Live2D v03 まぶたと口の正面確認版

[v02](../v02/README.md)の正面素材を基に、半閉眼ではまぶたに沿って虹彩を隠し、発話中の唇は一つの輪郭で描画します。[描画結果の比較](preview/kurumi-v03-runtime-comparison.jpg)と[四国めたん（ノーマル）の音声付き30秒動画](preview/kurumi-v03-front-speech.mp4)で確認できます。

## 編集素材

[42層の編集用PSD](source/kurumi-v03-lid-mouth-study.psd)は、初期表示をv02の通常顔と画素単位で一致させています。レイヤー名のL/Rは本人の左右です。

| PSDの追加レイヤー | 確認できる内容 |
| --- | --- |
| `Aperture_L/R_25/50/75` | 上まぶたと下まぶたに囲まれた、虹彩を表示する範囲のマスク |
| `EyeVisible_L/R_25/50/75` と `Lash_L/R_25/50/75` | 範囲内に切り出した元絵と、上まぶたに沿うまつ毛 |
| `MouthShape_25/50/75` | 唇の輪郭を一つにした発話途中の形 |

中間状態をPSDで見る場合は、該当する側の開眼・閉眼を非表示にし、同じ値の `EyeVisible` と `Lash` を表示します。口は元の開閉2層を非表示にして、対応する `MouthShape` を表示します。白い `Aperture` レイヤーはクリッピング素材なので、比較画像では非表示です。

[PSDの比較画像](preview/kurumi-v03-lid-mouth-comparison.jpg)と[作画の検証記録](verification/lid-mouth-study.json)を保存しています。通常顔の画素一致、左右それぞれ3段階のマスク外に残る眼素材が0画素であること、表示面積が開閉値に応じて増えることを確認しました。まぶたのベジェ曲線の制御点も収録しています。

## 正面の描画と検証

macOSのCubism Coreでv02のモデルを評価し、v03のまぶたと口の形を描画時に適用します。静止画の確認には Python 3、NumPy、Pillow、OpenCV、Cubism Core が必要です。動画を書き出す場合は FFmpeg も使用します。以下のコマンドはこのREADMEのあるディレクトリから実行します。Coreの場所が異なる場合は `--core` で指定します。

```sh
python3 runtime/render_front.py --left 0.5 --right 0.5 --mouth 0.5 --output /tmp/kurumi-v03.png
python3 runtime/render_front.py --motion controls --output /tmp/kurumi-v03-controls.mp4
```

音声付きの試写を再生成する場合は、[台本と調声データ](../v01/audio/README.md)で作成した30秒のWAVを `--motion speech --audio` に指定します。

[描画と動画の検証記録](verification/front-runtime-check.json)には、通常顔の画素一致、左右の目と口を個別に21段階動かしたときの変化範囲、30 fps・900フレーム中の閉眼位置を記録しました。音声は口の開閉と共通の時刻で書き出し、復号した音声と合成元の時間差は24 kHzで0サンプルでした。

動画は正面のオフライン描画です。Cubism編集原本とViewer用モデルへの組み込み、元の顔素材に残るまつ毛の小片、開閉端のつながり、Viewerでの再生と収録、顔向きと6表情、髪揺れ、手の動作は引き続き制作・検証が必要です。

## クレジットと利用条件

キャラクター・採用原画はこまいろ日和 / Komairo Hiyori。独自素材・文書・動画の映像部分には権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。合成音声はCC BY 4.0の対象外です。音声クレジットは **VOICEVOX:四国めたん**（ノーマル）です。[利用条件と音声規約](../v01/README.md#利用条件)

# 瀬尾凪　全身モデル動作紹介ショート｜3Dボーンv2

[縦型動画](nagi-3d-bone-v2-short.mp4) ／ [表紙](cover.jpg) ／ [使用モデル](../README.md)

[通しモーション](../runtime/motions/Sequence.motion3.json)をCubism Coreで再描画した開発版の紹介映像。モデルと動作の内容、再生速度は維持。前半は指先から靴までを画面内に収め、顔と口の動作はカメラを寄せ、最後に全身に戻る。冒頭0.5秒は待機。音楽付きでナレーションはない。口の開閉はモデルの動作例。

| 開始秒 | 見どころ |
|---:|---|
| 0.500 | 手を振る |
| 3.500 | 手を差し出す |
| 6.600 | おじぎ |
| 9.567 | 左右の重心移動 |
| 13.267 | 顔の左右往復 |
| 16.800 | 口の開閉 |

1080×1920、30 fps、18.9秒。H.264とAACステレオ48 kHz。全567コマと音声をデコードし、冒頭・各動作・末尾の画角を確認。完成ファイルの音量は約−14.3 LUFS、真のピークは約−1.0 dBTP。投稿・公開は未実施。

映像・モデルは瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../../LICENSE.md)。縦型に編集し、背景・動作名・進行表示を追加。BGMは本動画用のオリジナル曲。音階とリズムから合成し、外部の録音素材・音声合成サービスは使用していない。

再生成はWindows上で、Pythonから順に [core.py](core.py) に外部作業先・Cubism 5.3のapp・javac、[score.py](score.py) に同じ作業先、[movie.py](movie.py) に同じ作業先・FFmpegを渡す。Coreの描画には既存の[比較用レンダラー](../../../nagi-fullbody-new-art-v1/source/RenderComparison.java)を透過・倍解像度に変更して使用。NumPy、OpenCV、Pillow、Noto Serif JP、Noto Sans JP、Georgia、Bahnschriftが必要。

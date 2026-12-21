# 瀬尾凪　3Dボーンv2の全身モデル紹介

YouTube（各36.6秒、VOICEVOX：波音リツ） · [全身モーション紹介](https://www.youtube.com/watch?v=VTFXIWti9cU) · [3Dボーン・パーツ分割・完成表示の比較](https://www.youtube.com/watch?v=XgNwtm3Doa4)

[動作紹介](nagi-v2-introduction.mp4) ／ [構造と動きの比較](nagi-v2-comparison.mp4) ／ [開発モデル](../README.md)

どちらも横長 1920×1080、30 fps、36.6秒。紹介版は全身と拡大表示を併置。比較版の左は[共通骨格の推定値](../../psd-arm-fold/preview/frame-audit/arms/ray-fit/README.md)から両腕と指を正面・真上へ投影した図。真上の図は下が手前で、奥行きの原点は左右それぞれの肩。両肩を結ぶ細線は位置の目安。頭部や脚の3D骨格は含まない。

中央はCubism Coreの描画順、変形済み頂点、テクスチャの透明度とマスクから、各画素で最後に描かれた不透明度90/255以上のArtMeshを色分け。上腕は緑、前腕は水色、手・指は主にオレンジ、袖口は青。表示面の境界を強調しているため、色面は原画の線より太く見える。隠れた面やデフォーマ階層は表示しない。右は同じフレーム・同じ画角の通常描画。比較版は上半身を中心に表示する。

## 台本と同期

[全身原画v3のv19紹介動画](../../../nagi-fullbody-new-art-v3-tracking-v19/preview/nagi-v19-introduction-ritsu.mp4)から音声を再圧縮せずに使用。冒頭は[ナレーションv2](../../../voice-audition/narration-v2.txt)の[アクセント試聴版3](../../../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)。自己紹介には母音時刻と音量、後半には音量を使って口を動かした。表情・視線、まばたきと呼吸を加え、[v2の通し動作](../runtime/motions/Sequence.motion3.json)から対応する区間を等速で再描画。口の開閉は全編で発話に合わせた。モデル本体、配布ZIP、旧縦型動画は変更していない。

| 字幕開始（秒） | 内容 | 動作開始（秒） |
|---:|---|---:|
| 0.000 | 自己紹介 | 0.000 |
| 13.833 | あいさつ | 14.833 |
| 18.533 | 説明 | 19.100 |
| 22.933 | お礼 | 23.467 |
| 27.333 | 左右の重心移動 | 27.867 |
| 31.833 | 表情と視線 | 32.367 |

## 制作と利用条件

Windows、Cubism Editor 5.3付属Core、JDK 17、Python、NumPy、Pillow、OpenCV、FFmpeg、Noto Sans JP、Noto Serif JP、Georgia、Bahnschriftを使用。空の作業フォルダーを用意し、render.py に作業先、Cubismのappフォルダー、javac、ffmpegの順で渡す。続いて edit.py に作業先、ffmpeg、encode を渡す。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../../LICENSE.md)。原画を分割・変形し、動作を付け、図と字幕を合成。音声は **VOICEVOX：波音リツ**。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツ利用規約](https://www.canon-voice.com/terms/)を適用。

## 確認範囲

両MP4の映像と音声を末尾までデコードし、各1,098フレーム、開始時刻0、映像36.600秒・音声36.583秒を確認。両方のAACパケット列のSHA-256はv19と一致（e1d49e72367031af0b554c28b5ce068afc8d6c671e0228ecc4a0720363fd101b）。全コマの透明度から紹介版の全身表示の余白を計測し、四辺とも56 px以上。自己紹介、手振り、説明、お礼、顔の向きを抜き取り確認。顔を横に向けると、前髪と目の境界に小さな線の乱れが拡大表示で見える。今回はv2の描画を維持した。

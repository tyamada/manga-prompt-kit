# 小坂こよみ 自己紹介 開発版v51

[v50](../point-intro-v50/README.md)の自己紹介で、ガッツポーズから右腕を下ろす途中の6.900〜6.950秒と7.117〜7.433秒に、袖口から離れたコーラル色の点が見えた。右袖のテクスチャ19枚にあった独立した画素のかたまりだけを透明化した。

[Cubism Coreの拡大コマ送り](cuff-specks-comparison.jpg) · [描画の測定結果](measurements.json) · [修正位置](art/removed-fragments.json)

Cubism Coreで46コマを比較し、変更した24コマの差が点の周辺に限られることを確認した。こぶしの中心、手幅、袖口から手首への接続率はすべての比較コマで一致した。5.950秒の白抜け修正と、6.000秒・6.017秒のスカート脇の修正も画素単位で一致した。MOC3・モーション・表情はv50と同一。

## Mac版VTube Studioの実機比較

v50とv51を同じ入力・同じ固定画角（全身の高さ89.6%）で再生した。[採用音声I付き比較動画](koyomi-point-intro-v51-vts-comparison-voice-i.mp4)のv51側では、6.90秒付近は動画の約18.49秒、7.12〜7.45秒付近は約18.71〜19.04秒。テイクによって実機の取得位相が異なるため、同じ時刻の厳密な描画比較にはCubism Coreを使用した。[6.90秒付近の実機コマ送り](native-closeup-6.90.jpg) · [腕を下ろす途中の実機コマ送り](native-closeup-7.2.jpg)

音声パケットと映像時刻を保って2テイクを連結した。動画側の同期補正は行っていない。画面上の口の動きから測ったv51のずれは0.25〜1.8秒で10 ms先行、3.4〜4.8秒で1 ms遅れ。6.0〜7.5秒の数値は、画面から口の動きを測る手法で確定できなかった。[実機測定記録](native-verification.json)

## 再生成と利用条件

`source/remove_cuff_specks.py` に既存の `check_core.py`、v50ランタイム、v51ランタイムと袖素材の保存先を渡す。比較は `source/audit_cuff_specks.py` に両ランタイムと `art/targets.json` を渡して行う。

モデル・原画・資料には、権利を有する範囲で [CC BY 4.0](../../../LICENSE.md) を適用する。採用音声Iの **VOICEVOX:春日部つむぎ** には、[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) と [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule) が適用される。

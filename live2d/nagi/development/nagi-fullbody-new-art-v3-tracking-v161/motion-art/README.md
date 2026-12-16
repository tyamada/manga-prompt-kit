# 瀬尾凪「説明」0.667〜1.233秒の全身原画

30 fpsの「説明」から、腕の差し出しと右手のひらの返しを追える5時点を選び、全身原画案を新規作成しました。[全身と右腕の一覧](explain-0667-1233.jpg)では、頭頂と靴底を揃え、従来の0.833秒も並べています。透過PNGは画像生成時の寸法で保存しています。

| 時刻 | フレーム | 原画 | 作画上の目安 |
| --- | --- | --- | --- |
| 0.667秒 | F020 | [PNG](explain-0667.png) | 腕を斜め外へ差し出し、手のひらを返し始める |
| 0.767秒 | F023 | [PNG](explain-0767.png) | ひじを曲げ、斜めに見える手のひらと指の開きを描く |
| 0.833秒 | F025 | [既存PNG](../../nagi-fullbody-new-art-v3-tracking-v156/motion-art/explain-0833.png) | 小指の間隔と袖口を確認する中間姿勢 |
| 0.900秒 | F027 | [PNG](explain-0900.png) | 手のひらをさらに開き、指先はわずかに下を向く |
| 1.067秒 | F032 | [PNG](explain-1067.png) | 手のひらがほぼ上を向き、指の並びが水平に近づく |
| 1.233秒 | F037 | [PNG](explain-1233.png) | 手のひらを上に向け、指の力を抜いた差し出し姿勢 |

各時点のv161のCubism Core描画を関節姿勢の参照に、[採用原画v3「説明02」](../../nagi-fullbody-new-art-v3/art/explain-02.png)と既存の0.833秒原画を絵柄の参照にしました。拡大欄は時刻ごとに右手を基準に切り出しています。原画案の腕・手の位置や傾きにはフレーム間のばらつきがあり、待機原画と同じ座標での関節位置の照合とLive2Dへの組み込みは未実施です。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../../LICENSE.md)。組み込み前の作画資料です。

## 画像生成の指示

共通の指示に各時刻の姿勢を追加し、既存0.833秒原画と対象時刻のCubism Core描画を参照画像として指定しました。0.667秒と0.767秒は、袖口の高さとひじの位置の指示を具体化して描き直しました。

```text
Use case: illustration-story. Draw a brand-new, isolated full-body production key illustration of 瀬尾凪 (Seo Nagi), our original anime character, for her 「説明」 Live2D motion. Input 1 is the existing approved 0.833 s production drawing, controlling character design, body proportions, linework, colors, fixed straight-on camera and bodily stance. Input 2 is a Cubism render at the exact target time, controlling shoulder, elbow, wrist, palm and fingertip positions only. Redraw clean coherent anatomy and fabric from scratch. Match the exact full-body framing and vertical alignment of input 1, same head direction, stature, face, indigo hair and long front locks, teal ribbon, pale lavender shirt, navy pleated skirt with its existing hem, knee socks and brown shoes, feet both flat and separated the same distance. Keep her viewer-right arm relaxed near the skirt. Draw the character's RIGHT arm on the VIEWER'S LEFT according to this beat. Five anatomically correct digits with thin clear tapered line art, delicate outlines, subtle unified cel shading, no outlines outside the character. Draw one shirt cuff enclosing the wrist, convincing sleeve folds around elbow; the hair is behind her sleeve and has a few dark tapered contours with clean gaps. No double linework, no visual residue below the small finger. One character only, straight-on orthographic-like view, head to soles with tall 5:8 canvas and neutral framing like Input 1, fully transparent genuine alpha background, no contact shadow, labels, props, scenery or frame.
```

- 0.667 s: earliest. Right arm still has a clear down-and-out diagonal from shoulder through elbow and cuff. Cuff noticeably lower than in the other beats. Palm is only partly turned, fingers fan loosely down-left, with thumb angled toward upper left. Let the gesture reach horizontally well beyond the skirt.
- 0.767 s: elbow bent a little more; wrist slightly higher and nearer the torso than at start; the palm turns toward us, showing a narrower oblique palm with soft hanging fingertips and raised thumb.
- 0.900 s: right forearm nearly reaches the presentation level; hand is still sloping down-left slightly, thumb points diagonally up, four relaxed fingers separate gently, with a clear little-finger silhouette.
- 1.067 s: palm nearly fully upwards; the finger fan points primarily left, only slightly down. Elbow is bent, cuff is nearly level, the thumb is offset above softly curved fingers.
- 1.233 s: arrival; relaxed palm faces up and slightly forward, nearly level fan of fingers reaching left, thumb raised gently and fingertips slightly curled. Preserve the small change in wrist position from the motion reference.

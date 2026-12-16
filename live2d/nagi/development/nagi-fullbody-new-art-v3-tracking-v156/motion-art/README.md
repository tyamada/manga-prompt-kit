# 瀬尾凪「説明」0.833秒の全身原画

[透過PNG](explain-0833.png)は、30 fpsの25コマ目（F025）に対応する全身原画案です。「説明02」と待機原画を基準に、画面左の手のひらを返す途中の指、袖口、ひじ下の毛束を描き起こしました。透明背景付きの生成画像を 992 × 1586 px のまま保存しています。

- [採用原画v3「説明02」](../../nagi-fullbody-new-art-v3/art/explain-02.png)は、ポーズと描線の参照です。
- [v156の0.833秒の比較](../preview/explain02-v155-v156-overlay.jpg)とCubism CoreのF025は、動作時刻と関節位置の参照です。
- [採用原画v3の待機姿勢](../../nagi-fullbody-new-art-v3/art/idle.png)は、顔、衣装、頭身と接地姿勢の参照です。

画像の透明度128以上の輪郭を640 × 1024 px相当に換算すると、頭頂・靴底のY座標は原画案で約50・982 px、「説明02」で約51・981 pxです。足裏の横位置や手首・ひじの位置は目視の作画参照で、Live2Dに組み込むための位置合わせは未実施です。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../../LICENSE.md)。画像は画像生成ツールで新規作成しました。

## 画像生成に使った指示

```text
Use case: illustration-story. Create one brand-new full-body anime production drawing of the original character 瀬尾凪 (Seo Nagi), as the key drawing for F025 at 0.833 s of the 「説明」 Live2D motion.
References in order: 1 = approved Explain 02 full-body pose and character drawing, the primary reference for the clean style, hand, garment, and silhouette. 2 = the exact F025 pose timing and fixed-camera reference, for joint position only. 3 = the approved standing neutral full-body original, for face, body proportions, costume, hem height, and both feet.
Draw her facing front in the reference's fixed straight-on camera, from the crown to the bottoms of both brown loafers, centered on a tall 5:8 canvas with approximately 5% clearance above hair and 4% below soles. Keep head center, shoulders, collar, teal ribbon, waist, skirt hem, knees, navy knee socks and shoes on the neutral alignment in reference 3. Both feet stay in that stance, flat and on the same baseline. Keep Nagi's slender build, long straight dark indigo hair with asymmetric bangs, lavender-blue eyes, quiet neutral face, pale lavender-white long-sleeved blouse, blue-green ribbon, and pleated navy skirt. Exact action: on the viewer's left, her anatomical right arm extends diagonally down and out from the shoulder, her elbow gently bent, the forearm coming a short distance forward; the wrist stays naturally in line with the cuff. Her open right palm is partway through turning upward and toward the viewer, with the thumb pointing diagonally up-left, four separately legible naturally curved fingers angled slightly down-left, all five digits anatomically correct. The opposite arm hangs near the skirt. Use the actual arm angles and restrained reach of reference 2, with the crisp hand articulation of reference 1. Show the viewer-left back hair behind the elbow as two clear gently inward-curving outer locks and a darker third inner lock, all following the outline and narrow taper of reference 1. The sleeve overlaps the roots of the locks. Use tidy tapered thin indigo linework and clean matte cel shading, distinct strokes and natural gaps under the elbow. No fuzzy or duplicated lines, bright seams, or pale outlines in the hair. One isolated character on a genuinely transparent background, no shadow on the ground, no scenery, props, typography, labels, panels or margins represented by graphics. Keep the full figure in frame.
```

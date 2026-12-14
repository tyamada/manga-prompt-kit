# 瀬尾凪 新規全身原画 v3 パーツ分けPSD

[原画v3](../nagi-fullbody-new-art-v3/)を基に、待機と4動作の計17姿勢を640×1024pxのレイヤー付きPSDにしました。右・左は本人から見た方向です。

## PSDと表示確認

| 姿勢 | 編集用PSD | 確認画像 |
| --- | --- | --- |
| 待機 | [PSD](psd/idle.psd) | [通常表示・分割境界・髪と袖の非表示](preview/idle.png) |
| あいさつ | [01](psd/wave-01.psd) · [02](psd/wave-02.psd) · [03](psd/wave-03.psd) · [04](psd/wave-04.psd) | [右手を上げた姿勢](preview/wave-03.png) |
| 説明 | [01](psd/explain-01.psd) · [02](psd/explain-02.psd) · [03](psd/explain-03.psd) · [04](psd/explain-04.psd) | [手のひらを上に向けた姿勢](preview/explain-03.png) |
| お礼 | [01](psd/bow-01.psd) · [02](psd/bow-02.psd) · [03](psd/bow-03.psd) · [04](psd/bow-04.psd) | [深く傾いた姿勢](preview/bow-03.png) |
| 左右の重心移動 | [01](psd/shift-01.psd) · [02](psd/shift-02.psd) · [03](psd/shift-03.psd) · [04](psd/shift-04.psd) | [画面左に重心を移した姿勢](preview/shift-02.png) |

左右の上腕袖・前腕袖・袖口・手、後ろ髪・前髪・左右の毛束、左右の襟・リボン、顔の肌・首・左右の耳・目・眉・鼻・口を分けました。胴、スカート、脚と靴も別レイヤーです。元絵で隠れた顔の線は毛束の位置に応じて一部が見切れます。

額とこめかみ、毛束の下の髪の生え際・襟・ブラウス、目鼻口の下の肌を描き足しました。両肩にはブラウスの延長を、左右の袖の内側には上腕・前腕・手首の下地を入れています。前腕袖は、ひじと袖口の下に重なる布を別レイヤーにしました。確認画像の「髪と袖を非表示」では、前髪・左右の毛束と袖本体に加えて、袖の重なり用の布を隠し、下にある腕の肌を表示しています。

PSDを保存後に読み戻し、レイヤーの通常合成と元の原画を照合しました。描き足しと元絵が重なる内部画素では、通常表示の色を保つため、元絵側の不透明度を最大5/255補正しました。輪郭と位置は元の原画に揃えています。個々の変形と描画順は、Cubismでリグを組む際の確認項目です。[レイヤー名・元絵のハッシュ・軸候補の座標・読み戻し結果](verification.json)

## 再生成

Python 3、NumPy、Pillow、OpenCV、psd-toolsを使います。額の色の参考には、原画v3を基に前髪を上げた[作画の一部](input/forehead-tone.png)を使いました。袖の分割は[原画v1から採った関節ガイド](../nagi-fullbody-new-art-v1/art/registered-joints.json)を初期値にし、v3の袖口と手の境界に合わせて手首の位置を取り直しています。

```powershell
python source/build_psd.py ../nagi-fullbody-new-art-v3/art ../nagi-fullbody-new-art-v1/art/registered-joints.json ../nagi-fullbody-new-art-v3/measurements.json input/forehead-tone.png .
```

キャラクター・素材は、こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)

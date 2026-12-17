# 瀬尾凪 VRoid版 v01-alpha41 顔の輪郭と目鼻のバランス

[VRM 1.0](nagi-vroid-v01-alpha41.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha41-review.blend) · [原画との比較](nagi-vroid-v01-alpha41-reference.png) · [4方向の修正前後](nagi-vroid-v01-alpha41-comparison.png) · [表情16例](nagi-vroid-v01-alpha41-expressions.png)

## 原画に合わせた変更

[alpha40](nagi-vroid-v01-alpha40.md)とLive2Dの通常表情を左右の瞳の中心間隔と高さで揃えた。前版は下頬が広く、口から顎先までが短く見えた。頬の丸みを残して顎へ滑らかにつなぎ、顎先を約5.4 mm下げた。正面側の顔メッシュを地面から1,475 mmの高さで水平に切ったときの幅は131.4 mmから124.5 mmになった。

目の中心付近を軸に縦の開きを約1割広げ、上まつげを茶色から濃い紫黒へ変更。鼻先と口を少し上げ、横から見た突き出しを抑えた。肌は原画の暖かい色に合わせ、頬の影を薄くした。原画に比べて鼻の赤みと立体感、虹彩の細かい模様、髪の光沢が残る。髪・衣装・身体の形状は変更していない。

## Blender 5.3.0 での確認

VRM Add-onで両版を読み込み、同じ照明・正投影・通常表情で正面、左右30°、横90°を撮影。保存シーンを再度開き、カメラ4台、顔のシェイプキー59個の名前と順序、画像の埋め込みを確認した。通常時の正面・左右30°で、左右の虹彩各121頂点からカメラ方向へ飛ばした線と髪の交差はすべて0件。

表情ごとに頂点位置と法線の差分を再計算した。VRMの設定を基にBlenderで次の16例を正面から撮影した。

- 通常、笑顔、驚き、困り顔、半目、閉眼、母音「あ・い・う・え・お」。
- 笑顔＋あ＋半目、笑顔＋い＋閉眼、驚き＋う＋半目、困り顔＋え＋半目、困り顔＋お＋閉眼。重ねたときの笑顔と驚きは70%、困り顔は55%、母音は70%、半目は50%、閉眼は100%。

撮影した範囲で頬や口元に大きな破綻は見られなかった。困り顔とまばたきを重ねると目が細くなり、半目でも虹彩がほぼ隠れる。全組み合わせ、表情間の連続変化、配信アプリでの動作、歩行時の髪の揺れは未確認。

## 再生成と出典

[生成スクリプト](build_vroid_contour.py)と同じ場所に[顔の処理](build_vroid_face_refinement.py)、[VRM処理](build_vroid_rear_hair.py)、[画像の処理](build_vroid_uniform.py)を置き、Blenderから引数 `-- nagi-vroid-v01-alpha40.vrm nagi-vroid-v01-alpha41.vrm` で実行する。再生成したVRMと保存版のSHA-256は一致した。VRM書き出し後の調整で、[編集用VROID](nagi-vroid-v01-alpha01.vroid)は未更新。[VRoid Studio素材の出典・利用条件](README.md)

[Live2D通常表情の原画](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/neutral.png)は比較図用に拡大・トリミング。© 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原画は参照と比較にのみ使用した。

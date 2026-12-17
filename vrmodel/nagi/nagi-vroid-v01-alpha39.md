# 瀬尾凪 VRoid版 v01-alpha39 前裾の右側の丸み

[VRM 1.0](nagi-vroid-v01-alpha39.vrm) · [Blender確認シーン](nagi-vroid-v01-alpha39-review.blend) · [原画との比較・右側の拡大](nagi-vroid-v01-alpha39-reference.png) · [修正前後](nagi-vroid-v01-alpha39-comparison.png) · [動作検査結果](nagi-vroid-v01-alpha39-motion.json)

## 原画に合わせた変更

[alpha38](nagi-vroid-v01-alpha38.md)では正面から見て右側のプリーツが下へ丸く膨らんで見えた。Live2D待機原画の浅い弧に合わせ、中央のすぐ右から脇に向かう3面だけを調整した。各面の両端を結ぶ線から曲線の中央までの下がり量を以下に示す。値は原画との見比べで決めたモデル上の寸法。

| 正面での位置 | alpha38 | alpha39 |
| --- | ---: | ---: |
| 中央のすぐ右 | 2.9 mm | 1.7 mm |
| 右から脇に向かう次の面 | 2.7 mm | 1.5 mm |
| さらに脇寄りの面 | 2.2 mm | 1.2 mm |

変更したのは各面の内側7頂点、計21頂点の高さのみ。前裾8か所の段差は画面左から4、6、7、6.7、6、6、6、6 mmを維持。裾幅354.2 mm、前丈341.6 mmも同じ。原画と比べると中央のすぐ右の折り返しがやや斜めに見える。

## Blender 5.3.0 での確認

VRM Add-onでalpha39を読み込み、alpha38と同じ照明・正投影・腕を下ろした通常表情で正面、斜め32°、横、背面を比較。保存したシーンを再度開き、カメラ4台、顔のシェイプキー59個、ボタン4個を確認した。頂点数、ボーン、揺れ設定、テクスチャは前版と同一。

alpha31の記録済みの姿勢にalpha39の身体・衣装・髪を適用。静止から歩行、45°の方向転換、停止まで、右足始動の右折・左足始動の左折に首0°、±16.5°、±22°を組み合わせ、60 fpsで各273フレームを検査した。

- 全2,730フレームで、腿とスカート、胸元の毛束・後ろ髪とブラウス・スカート・リボン、リボンとブラウスの交差はすべて0件。
- 腰に対する裾の上方変位の95パーセンタイルの最大値は右折81.53 mm、左折77.75 mm。全10条件でalpha38の測定値と一致。
- 揺れの再計算、着席・しゃがみ、配信アプリでの外観は未確認。

## 再生成と素材

[生成スクリプト](build_vroid_hem_right.py)と同じ場所に[VRM処理](build_vroid_rear_hair.py)を置き、Blenderから引数 `-- nagi-vroid-v01-alpha38.vrm nagi-vroid-v01-alpha39.vrm` で実行する。VRM出力後の調整で、[編集用VROID](nagi-vroid-v01-alpha01.vroid)は未更新。[VRoid Studio素材の出典・利用条件](README.md)

[Live2D全身原画v3・待機](../../live2d/nagi/development/nagi-fullbody-new-art-v3/art/idle.png)は比較図用に拡大・トリミング。© 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原画は参照と比較にのみ使用。モデルの衣装にはVRoid版のメッシュとテクスチャを加工して使用した。

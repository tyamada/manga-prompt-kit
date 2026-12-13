# 瀬尾凪 全身原画v3 表情・追従試作v66

[v65](../nagi-fullbody-new-art-v3-tracking-v65/)を保全し、[v58の「お礼」全区間比較](../nagi-fullbody-phase-2-5/bow-v58/)で残っていた、待機時の画面左の袖とスカートの間の毛束とすき間を調整した。

- [同じ画角の通し比較（左 v65、右 v66）](preview/v65-v66-bow.mp4)
- [待機原画との重ね合わせ](preview/idle-gap-overlay.jpg)
- [測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v66.model3.json)

## 修正内容と確認

待機原画の毛先の内側にある小さな抜けと、袖脇の細いすき間を基準に、描画で広がって見えていた半透明の縁を絞った。共通待機の素材に反映し、「お礼」で待機へ戻る直前の2.300秒にも少量だけ補正を入れた。

Cubism Coreで0〜2.667秒の161点を同じ画角で比較した。修正範囲は待機と戻り直前の袖脇に収まり、途中の「お礼」の姿勢、耳・まぶた・両肩、胸元の修正はv65と一致した。裾の高さと左右の靴底座標の差は0 pxで、2.333秒に開始時と同じ待機姿勢へ戻った。

640×960の固定画角で袖脇の34×51 pxを照合した。待機原画との輪郭差は平均0.75 → 0.42 px、最大4.12 → 3.16 pxに縮まった。横線を確認する旧分割境界の測定値も全区間で一致した。

## 再生成

1. [v65の再生成手順](../nagi-fullbody-new-art-v3-tracking-v65/#再生成)でv65の作業先を用意する。
2. `python source/prepare_idle_sleeve_gap.py <v65作業先> <v66作業先>` で待機とその直前の毛先を調整する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v66.py <v65のruntime> <v66作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_idle_sleeve_gap.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し比較、重ね合わせ、測定値を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

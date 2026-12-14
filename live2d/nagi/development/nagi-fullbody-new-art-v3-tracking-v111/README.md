# 瀬尾凪 全身原画v3 表情・追従試作v111

[v110](../nagi-fullbody-new-art-v3-tracking-v110/)を保全し、「説明」の0.90秒付近でひじ下の後ろ髪に出る短い突起を整えた。0.87秒までの修正済み素材から次の作画に切り替わると、毛束の外縁が一部だけ画面左へ出ていた。原画の0.77秒と1.20秒で確認できる毛束の分かれ方を見ながら、突起の上下の輪郭をつないだ。腕を戻す途中にも同じ突起が見えたため、毛束の縁を同じ方法で調整した。

- [毛先のコマ送り比較](preview/explain-rear-hair.jpg)
- [差し出し始めから待機復帰までの通し比較（左 v110・右 v111、無音）](preview/v110-v111-explain.mp4)
- [各コマの変更範囲と測定値](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v111.model3.json)

## 確認結果

Cubism Coreの同じ画角で「説明」を待機復帰まで比較した。差分は0.900〜1.167秒と1.700〜1.900秒の16コマで、ひじ下の毛束の縁に収まった。代表5コマで突起を囲む範囲の暗色画素は各20〜30画素から0画素になった。手・袖口・靴と開始・終了の待機姿勢、0.77秒の指先、1.20秒の姿勢は画素単位で一致した。

ほかの4動作と顔向き5方向の描画もv110と一致した。1.17秒から1.20秒では、手のひら返しに伴って毛束全体のシルエットが変わる。

### VTube Studio実機確認

Windows版VTube Studioでv110・v111を読み込み、両方でスクリーンボタン5から同じ中央の全身画角に揃えた。ボタン2で「説明」を再生し、腕を差し出し、手のひらを返し、腕を戻して待機に復帰するところまで収録した。

[同じ画角の通し比較（左 v110・右 v111、無音）](vts-check/v110-v111-vts-explain.mp4) · [ひじ下の毛先の6時点拡大](vts-check/v110-v111-hair.jpg) · [収録・照合記録](vts-check/verification.json)

約0.90秒と、腕を戻す約1.70〜1.90秒では、v110でひじ下に見えた短い突起がv111の収録では見えなくなった。動画と拡大画像の時刻は、収録映像の腕の姿勢をCubism Coreのコマと合わせた目安。実カメラ・マイク入力を使わない条件で、両版とも動作中は目を閉じ、待機に戻ると開眼した。収録背景はVTube Studio付属。

収録クリップとCubism Coreの書き出しからは、`python vts-check/compare_vts.py <収録フォルダー> <v110描画出力先>` で比較資料を再生成する。

## 再生成

1. [v110の手順](../nagi-fullbody-new-art-v3-tracking-v110/#再生成)でモデルの素材とランタイムを用意する。
2. `python source/prepare_v111.py <v110作業先> <v111作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープには `-Xmx8g` を使う。
4. `python source/package_v111.py <v110のruntime> <v111作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の書き出し手順](../nagi-fullbody-new-art-v3-tracking-v109/art-comparison/#再生成)でv110とv111を描画し、`python source/verify_v111.py <v110描画出力先> <v111描画出力先>` で比較資料を作る。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従試作v78

[v77](../nagi-fullbody-new-art-v3-tracking-v77/)を保全し、「少し考える」のまぶたと眉を[表情原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)の50%・100%に近づけた。新しい `ParamNagiThinking` は既定値0、範囲0〜1。原画に対応するキーは0.5・1で、「少し考える」の表情ファイルから駆動する。

- [正面と左右斜めの通し比較（左 v77、右 v78、無音）](preview/v77-v78-thinking.mp4)
- [原画v2 50%・100%との重ね合わせ](preview/thinking-overlays.jpg)
- [0°・±8°の半目・閉眼・視線と開口の比較](preview/tracking-combinations.jpg)
- [測定値と再現入力](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v78.model3.json)

## 修正内容

左右の目に表情専用の変形キーを追加した。原画に合わせて上まぶたと下まぶたの高さ・傾きを調整し、閉眼に近づくほど変形を弱めた。虹彩は大きさを保って位置を追随させ、白目のクリッピングを維持した。眉の傾きと高さは左右で個別に設定し、顔素材や前髪に重なって残る薄い眉線を、周りの肌色で局所的に補修した。通常顔では表情専用の変更量が0になる。

## 確認結果

Cubism Coreで正面と左右斜め（顔角度X −8°、0°、＋8°）の開眼・半目・両目閉眼・片目閉じを比較した。正面の目と眉を含む範囲の平均RGB差は、255階調で50%が36.936 → 30.579、100%が38.478 → 32.725。眉の測定帯は50%が43.789 → 38.738、100%が46.711 → 44.112。特に目の開きと高さが原画に近づき、100%の眉の線・前髪との重なりには差が残る。

4.5秒の136コマで、表情を出してから左右を向き、まばたき・視線・口の開閉を重ね、正面の通常顔へ戻した。9条件で閉じた目に視線入力が出ないことを確認し、片目を閉じた場合は開いている側だけが反応した。口の範囲の描画差は通しで最大1階調。開始と終了は画素単位で一致した。

斜めの姿勢はモデルの動作確認で、表情の専用原画がある正面を形状の比較に使った。音声との同期とVTube Studio実機は今回の確認範囲外。

## 再生成

1. [v77の再生成手順](../nagi-fullbody-new-art-v3-tracking-v77/#再生成)でv77の作業先を用意する。
2. `python source/prepare_thinking.py <v77作業先> <v78作業先>` で眉の素材と編集用Javaを作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v78.py <v77のruntime> <v78作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_thinking.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で比較を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

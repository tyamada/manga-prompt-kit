# 折原すみれ v11 VTube Studio開発版

基準は全身 [v10](../v10-brow/README.md)（`3f0b6e8b226745b45fffab2aff18109c2a1a00c8`）。公開v10のCMO3は保全した。書き出しには作業領域に保存されていたv10編集データのコピーを使い、Cubism Editor 5.3.05でSDK 5.0を選択した。作業用CMO3は公開v10のCMO3とバイナリが異なるため、公開v10のランタイムを基準に描画を照合した。独立した表情プリセットと物理設定はv10に含まれていない。眉のAngle/Form、左右の笑い目と横髪、呼吸、既存のモーション3本を継承した。

- [VTube Studio用ZIP](sumire-v11-vtube-studio-sdk50.zip) · [導入手順](VTube-Studio.md) · [利用条件](LICENSE.md)
- [model3.json](runtime/sumire-v11-vts.model3.json) · [編集用CMO3](sumire-v11-vts.cmo3)
- [VTube Studioの入出力対応](parameter-mapping.csv) · [Cubism Coreの測定結果](core-verification.tsv) · [片目開閉の追加計測](core-wink-verification.tsv) · [まぶたの確認画像](eye-transition-check.png)
- [同画角・同音声の比較試写](sumire-v10-v11-comparison.mp4)。左がv10、右がSDK 5.0向けv11。傾き付き紹介モーションを固定画角で19.7秒描画し、既存の **VOICEVOX:雨晴はう**（ノーマル）の音声を使用した。

## 検証範囲

WindowsのSteam版 VTube Studio 1.35.10でモデルの読み込みと自動セットアップを確認した。開閉の出力範囲をモデルの0〜1に合わせ、口形と開閉を別の入力に設定した。体Z・左右横髪には頭Zを小幅で割り当て、呼吸はVTube Studioの自動呼吸を使用した。

Cubism Coreで顔X 0°・±8°、体Z 0・±4、開眼・半目・閉眼、笑い目、口形と開口、視線、眉、呼吸、左右横髪の組み合わせを比較した。540姿勢でv10とv11の頂点座標、不透明度および描画順が一致した。片目ずつの開閉も540姿勢で比較し、頂点座標、不透明度および描画順は一致した。閉眼時に白目・虹彩が隠れ、眼鏡と前髪の重なりも維持された。比較試写用の固定画角の描画は両版で591フレームすべて一致した。

Steam版で `Introduction` を起動して、終了後まで21秒間のモデル出力を記録した。顔Xの絶対値の最大は12°、口開きの最大は0.85で、終了後は両方とも0に戻った。紹介モーションを終了させてから、合成入力による追従を別に試験した。[紹介モーション出力CSV](vts-introduction-playback.csv)

VTube Studio公式APIで、正面と左右斜めの30ケースを測定した。口開き0.55と笑顔入力0.6の組み合わせでは、口開き約0.55、口形約0.39、左右の笑い目約0.60を同時に出力した。半目時は左右とも約0.50。閉眼入力を保持したときは左右とも約0.001まで下がった。顔Z入力8°で体Zは約1.05、左右の横髪は約+0.065／−0.065だった。[合成入力とモデル出力CSV](vts-api-tracking.csv)

約150msの両目・片目の閉眼入力を三方向で再測定した。左右のまばたきの平滑化を10から2へ調整すると、各ケースで閉じた側の最小出力は約0.041〜0.065から0.036〜0.059へ下がった。片目を閉じた際に反対側は約1.00を保ち、半目入力0.5に対する左右の出力は約0.50だった。ZIP内の設定に平滑化2を反映した。実際のカメラ・マイクによる追従、およびMacなどWindows以外での動作は未確認。

[調整後の短いまばたきCSV](vts-api-short-blinks-smoothing2.csv) · [調整後の半目CSV](vts-api-half-open-smoothing2.csv)[短いまばたきの時系列CSV](vts-api-short-blinks.csv)

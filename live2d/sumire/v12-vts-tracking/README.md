# 折原すみれ v12 VTube Studio 開発版

全身の [公開v11](../v11-vtube-studio/README.md)（`4ae173828f7551fc2b3bd815c78f50f52cdd242f`）を基準に、左右別の眉入力と胸元の胴体X・Yを追加した。作業開始時の `main`（`a45c116`）に、すみれの後継版はなかった。v11のCMO3と配布物はそのまま残した。基準ZIPとWindowsのインストール済みv11を照合し、MOC3、テクスチャ、各モーション、model3.json、cdi3.jsonがバイト単位で一致した。VTube Studio設定ファイルの保存内容には差があり、評価対象の割り当ては共通眉と左右開閉の平滑化2だった。

- [VTube Studio用ZIP](sumire-v12-vtube-studio-sdk50.zip) · [導入手順](VTube-Studio.md) · [利用条件](LICENSE.md)
- [編集用CMO3](sumire-v12-vts.cmo3) · [ランタイム入口 model3.json](runtime/sumire-v12-vts.model3.json) · [パラメータ対応表](parameter-mapping.csv)
- [v11・v12の固定画角比較](../../../docs/media/sumire-v11-v12-brow-body-comparison.mp4)（10秒、無音） · [音声付き紹介の通し動画](../../../docs/media/sumire-v12-introduction-preview.mp4)（19.7秒、VOICEVOX:雨晴はう）

固定画角の比較では、左眉、右眉、顔Xと胴体X、顔Yと胴体Yの順に、同じ入力で動かした。胴体X・Yの区間では頭の角度も両版で同じ値を使い、胸元の違いを見比べられる。

## 変更内容

| VTube Studio入力 | Live2D出力 | 入力範囲 | モデル範囲・既定値 | 確認範囲 |
| --- | --- | --- | --- | --- |
| `BrowLeftY` | `ParamBrowLY` | 0〜1 | −1〜+1、0 | 片側で約+0.70 |
| `BrowRightY` | `ParamBrowRY` | 0〜1 | −1〜+1、0 | 片側で約−0.70 |
| `FaceAngleX` | `ParamBodyAngleX` | −30〜+30 | −10〜+10、0 | 合成入力で約±2.67、描画で±4 |
| `FaceAngleY` | `ParamBodyAngleY` | −20〜+20 | −10〜+10、0 | 合成入力で約±3.95、描画で±4 |
| `FaceAngleZ`（既存） | `ParamBodyAngleZ` | −30〜+30 | −10〜+10、0 | VTube Studio出力上限は既存の±4 |

眉の上下・角度・形のキーフォームを継承した。胸元は `Torso_collar_neck_visible` の内側3頂点にキーを設け、首・襟・肩の外周を既存の変形に留めた。胴体X・Yの手付けは各±4を目安にできる。既存のID・既定値、眼鏡、笑い目、左右の目の平滑化2、視線、口形、リップシンク、呼吸、左右の横髪を維持した。既存モーション3本を同一ファイルで収録し、左右の眉と胴体X・Yを重ねた紹介モーションを追加した。個別の表情ファイルと物理演算ファイルは基準版にない。

CMO3をCubism Editor 5.3.05のモデル保存機能で更新し、同版の書き出し機能でSDK 5.0のMOC3を生成した。既存アトラスを引き継ぎ、全ArtMeshでUV、パラメータ範囲・既定値、体X・Yが0のときの描画順と形状を比較した。

## 検証結果

- **VTube Studioの入力と出力**。Windows Steam版1.35.10に両版を読み込み、公式APIで顔X 0・±8度の計96ケースを記録した。v11では共通眉入力0.8が左右それぞれ約+0.597になり、左右独立の入力と胴体X・Yの出力は0だった。v12では左眉0.85で左+0.697／右0、右眉0.15で右−0.696／左+0.0035となった。右眉の試験は左眉の試験に続けて行っている。顔X ±8度で胴体Xは約±2.667、顔Y ±8入力で胴体Yは約±3.95、顔Z ±15入力で胴体Zは約±1.95。縦視線−0.20／+0.22は約−0.197／+0.218。出力は平滑化中の実測値。[追従CSV](vts-api-tracking.csv)
- **発話と目**。口開き0.55と笑顔0.6を重ねた半目は、左右約0.50、口開き0.55だった。約130 msの両目・片目の閉眼では対象側が約0.050〜0.059まで閉じ、片目の場合は反対側が約0.999を維持した。Cubism Coreの完全閉眼では白目と虹彩が隠れた。眼鏡、前髪、開眼から半目への形も組み合わせ姿勢で確認した。[短いまばたきCSV](vts-api-short-blinks.csv) · [組み合わせ姿勢](core-combined-pose-check.png)
- **描画**。Cubism Coreで378姿勢を検証した。入力±4でv12の胸元の最大変位は胴体X単独で約1.21 px、Y単独で約1.08 px、組み合わせで約1.71 px（1024 px幅のモデル座標）。v11では対応する入力で変形しなかった。追加された変形による胸元外周の移動は0.00004 px未満で、他のArtMeshは一致した。左右の眉上下は同じArtMesh内の別々の頂点を動かした。縦視線は両虹彩を動かし、顔Y・顔Z・胴体Zは既存の変形を維持した。固定画角の動画と組み合わせ姿勢で、顎・首・襟と髪・肩の接続を確認した。[Cubism Core測定](core-body-tracking.tsv)
- **紹介再生**。Windows Steam版で `Introduction Tracking` を起動し、終了後まで約20.4秒を記録した。口開きは最大0.85、胴体Xは約−2.09〜+3.38、胴体Yは約−2.92〜+3.28。VTube Studio内の紹介モーションは無音で、音声付き動画は同じモーションを別途描画し、公開v11のナレーションを重ねた。[紹介再生CSV](vts-introduction-playback.csv)
- **紹介終了後の正面復帰**。Windows Steam版1.35.10で、公式APIの合成入力を正面・閉口にそろえてから `Introduction Tracking`（19.7秒）を再生した。再生開始後は入力を追加せず、出力だけを測定した。再生中の口開きは最大0.85。終了後の最初の測定点（再生開始から19.766秒）で、顔XYZ（`ParamAngleX/Y/Z`）、胴体XYZ（`ParamBodyAngleX/Y/Z`）、口開き（`ParamMouthOpenY`）はすべて0に戻った。終了後の41測定点すべてで0を維持し、最終測定点は23.641秒だった。VTube Studioの画面でも顔と胴体が正面を向き、口が閉じていることを確認した。[正面復帰・閉口の測定CSV](vts-introduction-return.csv)

実カメラ・実マイクによる追従、照明や認識環境の違い、Windows以外のSteam版、体X・Yの実用範囲±4を超える姿勢は未検証。

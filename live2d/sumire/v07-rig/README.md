# 折原すみれ Live2D v07 全身開発版

2026年12月1日。上半身の顔・口・眼鏡はv02、全身原画はv03を分割したv05、目の素材はv06、紹介の台詞・顔角度・口のカーブ・合成音声はv04を使用。採用プロフィールの丸眼鏡・茶色のボブと、2026年11月18日版の冬の室内制服（白長袖、紫のリボン、ラベンダーのVネックベスト）に合わせた。[採用プロフィール](https://github.com/tyamada/manga-prompt-kit/releases/tag/pixiv-tameshibu-characters-20261109-v1) · [衣装設定](../../series/tameshibu/wardrobe-20261118/README.md)

## 編集・再生

- 編集の続きは `sumire-v07-full-body.cmo3` を Cubism Editor 5.3.05（FREE版）で開く。v02からコピーした頭部の階層を位置合わせ用デフォーマで54%に縮小し、v05の `Head_reference` で位置を合わせた。参照頭部と旧開眼素材は非表示で、書き出しからも除外した。
- 紹介ショートからは `live2d/sumire/v07-rig/runtime/sumire-v07-full-body.model3.json` を参照する。ZIP単体を展開した場合は、展開先の直下に同じ `model3.json` がある。テクスチャは1枚、2048×2048、書き出し形式はSDK 5.3。
- Cubism Viewer (for OW) 5.3.05で `model3.json` を開く。モーションツリーの `Introduction` は19.7秒、`Acceptance` は31秒。音声は確認映像に収録した。小物は映像の画面右に描いた地図カード。
- 紹介モーションの再生成は `python build_introduction.py <v04のsumire-introduction.motion3.json> runtime/motions/sumire-introduction.motion3.json`。v04の発話カーブは維持し、視線・眉・笑い目・横髪の8カーブを追加した。v05の検証モーションには変更を加えていない。

## リグと確認範囲

| 対象 | 既定値 | 確認した値と動作 |
| --- | --- | --- |
| `ParamAngleX/Y/Z` | 各0 | X −4〜+13、Y −10〜+7、Z −5〜+8。顔とともに眼鏡のリム・ブリッジ・つるが追従し、両レンズ越しに目が見える |
| `ParamEyeBallX/Y` | 各0 | X −0.21〜+0.61、Y −0.20〜+0.22で左右の虹彩が移動。X/Yの組み合わせも設定 |
| `ParamEyeLOpen` / `ParamEyeROpen` | 各1 | 0、0.5、1で同じ側の開口マスク・白目／まつ毛・閉眼線が変化。閉眼は対応する虹彩のマスクを外し、閉眼線を表示 |
| `ParamEyeLSmile` / `ParamEyeRSmile` | 各0 | 0〜1で同じ側の白目／まつ毛と開口マスクが変形。半目のキーフォームも調整 |
| `ParamBrowLY` / `ParamBrowRY` | 各0 | −1〜+1で頭部ArtMeshの左右の眉を個別に変形。こよみの `ParamBrowLAdjustY` / `ParamBrowRAdjustY` にそれぞれ対応 |
| `ParamHairSideL` / `ParamHairSideR` | 各0 | −1〜+1で `HairSideDetail` の左右の毛先を操作。紹介ではうなずき・顔上げの直後に短い揺れを加えた |
| `ParamMouthOpenY` / `ParamMouthForm` | 各0 | 開閉0〜1と口形−1〜+1を既存口メッシュに適用。2本の全1521フレームで旧口線の不透明度が0 |
| `ParamBreath` | 0 | 0〜1で全身版の胴中央の頂点が変形 |

`parameter-audit.tsv` はCubism Coreで1 IDずつ値を変えたときの頂点・不透明度の変化。 `motion-audit.tsv` は同Coreで2本を30 fpsで走査したパラメータ範囲。Viewerでは別フォルダーに展開した配布物を読み込み、紹介の視線・発話・まばたき、検証の斜め発話と開閉、正面への復帰を再生確認した。

全身版は上半身の顔・呼吸を中心とするリグ。袖・腰・スカート・手足の分割を保持している。身体の独立ポーズや大きな関節可動に向けた隠れ面の補描はこの確認範囲外。眼鏡の透明部はv02のリム素材に含まれ、独立レンズ用ArtMeshはない。顔向きはv02の変形を継承しており、大きな横顔は検証範囲外。

## 出典と利用条件

『ためし部』・折原すみれ © こまいろ日和／校内くらし試作部。原画・モデル・映像部分は、権利を保有する範囲でCC BY 4.0。再配布・改変時は作者、出典、ライセンスと変更内容を示す。[モデルのクレジット](../README.md#クレジットと利用条件) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)

音声は **VOICEVOX:雨晴はう**（ノーマル、話速0.94、音高−0.04）。v04の確認映像と同じ合成音声を使用。音声の再利用にはVOICEVOXと音声ライブラリの利用規約が適用され、VOICEVOXのクレジットを表示する。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [雨晴はう利用規約](https://amehau.com/rules/amehare-hau-rule)

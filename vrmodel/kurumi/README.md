# 三輪くるみ VRモデル

## 開発版 v01-alpha01

2026年12月1日。『ためし部』の三輪くるみを、足裏から髪の頭頂部まで157 cm（結び髪を除く）の全身アバターにした最初の試作です。採用原画から栗色のポニーテール、左寄りの黄色いシュシュ、白い巻き袖ブラウス、黄色い胸リボン、濃紺の制服スカート、本人左腕の時計を立体化しました。頭部の丸み、毛束の奥行き、背中側の衣装は試作時の造形です。

![正面・側面・背面・手振り](kurumi-vr-v01-alpha01-preview.png)

- [VRM 1.0モデル](kurumi-vr-v01-alpha01.vrm)は読み込み時の初期姿勢がTポーズです。
- [表情比較](kurumi-vr-v01-alpha01-expressions.png)は、上段が通常・嬉しい・驚き、下段がひらめき・意気込み・気づきです。
- [編集・再生成用Pythonソース](build_vrm.py)は[こよみの試作コード](../koyomi/build_vrm.py)の形状処理・書き出し・プレビューを共用します。この開発版はPythonで生成しました。VRoid StudioやBlenderで作り込む工程は下の制作計画に残しています。

Python 3.10以降で、このREADMEのあるフォルダーから実行します。

```sh
python build_vrm.py --preview
```

正面・側面・背面・手振りの開発用描画と6表情の比較を目視しました。書き出しファイルは122メッシュ・49,720三角形・57ボーン（Humanoid 51、髪6）です。骨格とウェイト、左右のまばたき、母音5種、視線4方向、表情の割り当て、ポニーテールのSpring Boneと頭・肩のコライダー3個を構造検査し、同じVRMを再生成できることを確認しました。

VRM対応アプリでの読込、髪と衣装の実動作・貫通、母音の口同期、VRChat・Questは未検証です。通常顔は初期状態で、3つのカスタム表情には `idea`、`determined`、`noticed` を使用します。合成音声はモデルに収録していません。

## v01制作計画

採用原画、Live2Dの顔と表情資料、こよみのVRM試作の構成を参照します。

## 採用する外見

| 項目 | v01の基準 |
| --- | --- |
| 顔 | 茶色の大きな瞳、前髪の束と顔まわりの横髪。通常顔は口角を軽く上げる |
| 髪 | 栗色の高いポニーテール。黄色いシュシュを本人左寄りに置き、毛束を後方へ流す |
| 衣装 | 袖をまくった白ブラウス、黄色の胸リボン、濃紺プリーツスカートとハイソックス、茶色のローファー |
| 小物 | 黄色い腕時計は本人の左腕。採用絵の段ボール箱はポーズ確認後に独立した小物として検討 |
| 側面・背面 | 右向きの作画ラフで前髪・顎・首を確認する。後頭部の毛流れ、ポニーテールの奥行き、背面の衣装は既存案と整合するよう仮造形し、三面図で確認する |

[採用プロフィール](../../examples/published/kurumi-profile/README.md) · [採用原画の正面と全身](../../live2d/kurumi/development/v01/preview/kurumi-v01-adopted-reference.jpg) · [本人右向きの作画ラフ](../../live2d/kurumi/development/v01/preview/kurumi-v01-right-turn-study.png)

## 作り方

1. **VRoid Studioで素体を作る。** 目・顔・体型、ブラウス、スカート、靴を合わせ、本人左寄りの結び位置と顔まわりの束を作る。足裏から頭頂までを157 cmの基準とし、高い結び髪の先端は計測から除く。編集用の `.vroid` を保存し、VRM 1.0を書き出す。[動作環境](https://vroid.com/studio) · [VRM書き出し](https://vroid.pixiv.help/hc/en-us/articles/15760756822297)
2. **Blenderで固有形状とリグを調整する。** VRM Add-onで読み込み、シュシュ、ポニーテールの立体形状、巻き袖、胸リボン、左腕の時計を整える。肩・肘・手首と指を曲げ、袖や時計の追従を確認する。ポニーテールにSpring Boneを設定し、頭・肩のコライダーで貫通を確認する。編集用の `.blend` を保存し、配布候補の `.vrm` を書き出す。[Blender対応環境](https://www.blender.org/download/) · [VRM Add-on](https://vrm-addon-for-blender.info/ja-jp/)
3. **Live2Dの演技を3Dで作り直す。** まぶた・口・視線は3Dのシェイプキーやボーンで組む。通常・嬉しい・驚き・ひらめき・意気込み・気づきを既存の演技資料と照合する。VRMの `neutral`・`happy`・`surprised` を対応させ、残る3表情はカスタム表情とする。まばたきと母音5種（`aa`・`ih`・`ou`・`ee`・`oh`）を別に割り当て、笑顔と発話が重なった状態も確認する。[表情資料](../../live2d/kurumi/development/v01/README.md#6表情) · [Live2D v03のまぶたと口](../../live2d/kurumi/development/v03/README.md) · [VRM 1.0 Expression](https://vrm.dev/vrm1/expression/)
4. **書き出したVRMで確認する。** 制作ツールと別のローダーとして、pixivのthree-vrmサンプルを使い、モデルの読込、三面表示、手振り、まばたき、視線、全表情を確認する。四国めたん（ノーマル）の既存台本・調声で短い口同期試写を作り、口形と音声のタイミングを確認する。[three-vrmサンプル](https://github.com/pixiv/three-vrm/tree/release/packages/three-vrm/examples) · [台本と調声](../../live2d/kurumi/development/v01/audio/README.md)

手元にあるこよみv01のPython生成スクリプト（`vrmodel/koyomi/build_vrm.py`）は、同じ出力形式で骨格・表情・プレビューを早く試す場合に使える。使う場合は出力先をくるみ用に分け、髪型、衣装、体格と表情を新規に調整する。

## v01の確認項目

| 確認 | 合格条件 |
| --- | --- |
| 外見 | 正面・横・背面・斜めで髪と衣装の輪郭を確認でき、左腕の時計と左寄りのシュシュが採用原画と一致する |
| 骨格と衣装 | Humanoidで読める。手振り、腕を下ろす、膝を軽く曲げる動作で、袖・スカート・髪に目立つ貫通がなく、時計が手首に追従する |
| 表情と口 | 6表情と母音5種を個別に動かせる。半閉眼で虹彩のはみ出しがなく、開口で閉じ口線が重ならない。笑顔と発話の同時再生でも口形を判別できる |
| 出力 | 編集原本、VRM 1.0、プレビュー、確認したローダー名と結果、素材の出典・利用条件を記録する |

初回の出力先はVRM 1.0対応アプリを想定。VRChat向けに進める場合はVRChat Creator Companion、Unity、Avatars SDKで別途動作を確認する。Quest単体はAndroid向けのシェーダー、容量、パフォーマンス制約を確認し、対象端末で検証する。[VRChatのアバター制作](https://creators.vrchat.com/avatars/creating-your-first-avatar/) · [Android・Quest向けガイド](https://creators.vrchat.com/platforms/android/)

## クレジット

キャラクター・採用原画は、こまいろ日和 / Komairo Hiyori。新規モデルに外部の衣装・テクスチャ・モーションを使う場合は、配布可能な条件とクレジットを素材ごとに確認する。試写に音声を使用する場合は **VOICEVOX:四国めたん** と表記し、音声の利用条件を別途適用する。[プロジェクトのライセンス](../../LICENSE.md) · [既存素材・音声の利用条件](../../live2d/kurumi/development/v01/README.md#利用条件)

# 三輪くるみ VRモデル

## 開発版 v01-alpha02

2026年12月1日。口の開きと口角を別々に調整し、笑顔や意気込みの表情を出したまま母音5種を動かせるようにしました。上の歯は開口に追従します。驚きと気づきは、発話による口形の変化をVRMの `overrideMouth: blend` で抑えます。まばたきは白目・虹彩・まつ毛が同じ閉じ目の曲線に向かうように調整し、左右を個別に動かせます。肩はブラウスと袖の境目を腕の上げ下げに合わせて調整しました。

- [VRM 1.0モデル](kurumi-vr-v01-alpha02.vrm)
- [全身プレビュー](kurumi-vr-v01-alpha02-preview.png)
- [6表情の比較](kurumi-vr-v01-alpha02-expressions.png)
- [発話・まばたき確認](kurumi-vr-v01-alpha02-articulation.png)。上段は笑顔と「あ・い・う・え・お」、下段は視線を上げながら本人左目だけを0・25・50・75・100%の順に閉じています。

書き出したVRMを生成器とは別の読み取りコードで解析しました。57ボーン、123メッシュ、49,872三角形、17の表情チャンネル、左右のまばたきの参照先を確認しました。5表情・5母音をそれぞれ5段階の重みで組み合わせた625通りで、上下の口の輪郭が交差せず、歯の輪郭が口の内側に収まることを確認しました。手振りの試作描画と、同一のVRMを再生成できることも確認しています。

最新の[生成コード](build_vrm.py)は Python 3.10以降で、このフォルダーから `python build_vrm.py --preview` で実行できます。

### Windowsでの読み込みと30秒試写

- **VRoid Studio 2.17.0** の着せ替え機能で、alpha02を素体として読み込みました。正面のTポーズを表示し、標準モーションで首・腕・手の姿勢と腕時計の追従を確認しました。動作中に太ももがスカートを突き抜ける箇所があります。
- [口同期の30秒試写](kurumi-vr-v01-alpha02-lipsync.mp4)は、同一のVRMを書き出せる生成コードで映像を描画し、Live2D v03の採用済み音声を使いました。保存されたAudioQueryの母音・子音の長さを7区間の実尺に合わせて伸縮し、音量を使って無音時の母音ウェイトをゼロにしています。900フレーム中265フレームで、5種類すべての母音を使いました。映像と音声はいずれも0秒開始・30秒で、復号後の音声は元動画とSHA-256が一致しました。母音ごとの時刻は推定です。音声は **VOICEVOX:四国めたん**（ノーマル）で、CC BY 4.0の対象外です。
- VRM対応アプリ内でのリアルタイム口同期、髪の衝突判定、VRChat・Questでの動作は未検証です。

Python 3.10以降とFFmpeg（libx264・libass対応）で試写を再生成できます。次の2件をこのフォルダーに保存してください。別の場所に保存する場合は各引数にそのパスを指定します。

- [音声用JSON](https://raw.githubusercontent.com/tyamada/kurumi-live2d/main/development/v01/audio/kurumi-v01-audio-queries.json) を `kurumi-v01-audio-queries.json` として保存
- [音声入りMP4](https://github.com/tyamada/kurumi-live2d/releases/download/migration-2026-12-29/v03--preview--kurumi-v03-front-speech.mp4) を `kurumi-v03-front-speech.mp4` として保存

```sh
python verify_lipsync.py kurumi-vr-v01-alpha02-lipsync.mp4 --queries kurumi-v01-audio-queries.json --narration kurumi-v03-front-speech.mp4
```

## 開発版 v01-alpha01

2026年12月1日。『ためし部』の三輪くるみを、足裏から髪の頭頂部まで157 cm（結び髪を除く）の全身アバターにした最初の試作です。採用原画から栗色のポニーテール、左寄りの黄色いシュシュ、白い巻き袖ブラウス、黄色い胸リボン、濃紺の制服スカート、本人左腕の時計を立体化しました。頭部の丸み、毛束の奥行き、背中側の衣装は試作時の造形です。

![正面・側面・背面・手振り](kurumi-vr-v01-alpha01-preview.png)

- [VRM 1.0モデル](kurumi-vr-v01-alpha01.vrm)は読み込み時の初期姿勢がTポーズです。
- [表情比較](kurumi-vr-v01-alpha01-expressions.png)は、上段が通常・嬉しい・驚き、下段がひらめき・意気込み・気づきです。
- この版はPythonで生成し、[こよみの試作コード](../koyomi/build_vrm.py)の形状処理・書き出し・プレビューを共用しました。alpha01を再生成する場合はコミット `01727ce` 時点のソースを使用します。VRoid StudioやBlenderで作り込む工程は下の制作計画に残しています。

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

[採用プロフィール](../../examples/published/kurumi-profile/README.md) · [採用原画の正面と全身](https://raw.githubusercontent.com/tyamada/kurumi-live2d/main/development/v01/preview/kurumi-v01-adopted-reference.jpg) · [本人右向きの作画ラフ](https://raw.githubusercontent.com/tyamada/kurumi-live2d/main/development/v01/preview/kurumi-v01-right-turn-study.png)

## 作り方

1. **VRoid Studioで素体を作る。** 目・顔・体型、ブラウス、スカート、靴を合わせ、本人左寄りの結び位置と顔まわりの束を作る。足裏から頭頂までを157 cmの基準とし、高い結び髪の先端は計測から除く。編集用の `.vroid` を保存し、VRM 1.0を書き出す。[動作環境](https://vroid.com/studio) · [VRM書き出し](https://vroid.pixiv.help/hc/en-us/articles/15760756822297)
2. **Blenderで固有形状とリグを調整する。** VRM Add-onで読み込み、シュシュ、ポニーテールの立体形状、巻き袖、胸リボン、左腕の時計を整える。肩・肘・手首と指を曲げ、袖や時計の追従を確認する。ポニーテールにSpring Boneを設定し、頭・肩のコライダーで貫通を確認する。編集用の `.blend` を保存し、配布候補の `.vrm` を書き出す。[Blender対応環境](https://www.blender.org/download/) · [VRM Add-on](https://vrm-addon-for-blender.info/ja-jp/)
3. **Live2Dの演技を3Dで作り直す。** まぶた・口・視線は3Dのシェイプキーやボーンで組む。通常・嬉しい・驚き・ひらめき・意気込み・気づきを既存の演技資料と照合する。VRMの `neutral`・`happy`・`surprised` を対応させ、残る3表情はカスタム表情とする。まばたきと母音5種（`aa`・`ih`・`ou`・`ee`・`oh`）を別に割り当て、笑顔と発話が重なった状態も確認する。[表情資料](https://github.com/tyamada/kurumi-live2d/blob/main/development/v01/README.md#6表情) · [Live2D v03のまぶたと口](https://github.com/tyamada/kurumi-live2d/blob/main/development/v03/README.md) · [VRM 1.0 Expression](https://vrm.dev/vrm1/expression/)
4. **書き出したVRMで確認する。** 制作ツールと別のローダーとして、pixivのthree-vrmサンプルを使い、モデルの読込、三面表示、手振り、まばたき、視線、全表情を確認する。四国めたん（ノーマル）の既存台本・調声で短い口同期試写を作り、口形と音声のタイミングを確認する。[three-vrmサンプル](https://github.com/pixiv/three-vrm/tree/release/packages/three-vrm/examples) · [台本と調声](https://github.com/tyamada/kurumi-live2d/blob/main/development/v01/audio/README.md)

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

キャラクター・採用原画は、こまいろ日和 / Komairo Hiyori。新規モデルに外部の衣装・テクスチャ・モーションを使う場合は、配布可能な条件とクレジットを素材ごとに確認する。試写に音声を使用する場合は **VOICEVOX:四国めたん** と表記し、音声の利用条件を別途適用する。[プロジェクトのライセンス](../../LICENSE.md) · [既存素材・音声の利用条件](https://github.com/tyamada/kurumi-live2d/blob/main/development/v01/README.md#利用条件)

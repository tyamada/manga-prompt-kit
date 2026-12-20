# 瀬尾凪 フェーズ3 v1　全身原画v3・PSD組み込み版

[編集用CMO3](nagi-phase3-v1-psd.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-psd-VTS.zip) ／ [6動作の無音動画](preview/psd.mp4) ／ [全身比較](preview/comparison.png) ／ [顔比較](preview/face.png)

[素材分け・補完PSD](../original/parts-v3-fill/README.md)の131枚を各1枚のArtMeshとして組み込み、元の79枚と補完41枚を初期表示、切り替え用11枚を初期非表示にした。フェーズ3で新作済みの手差分3枚と、肩・肘・手首のつなぎ6枚と頭部の裏地1枚を加え、141メッシュ、アトラス1枚。v195のモデル・動作データは使っていない。[前の新作](../original/README.md)と別のIDで書き出した開発版。

## 構造

[制作計画](../../../docs/fullbody-new-rig-plan-2026-12-18.md)と公式の[立体的に顔を動かす準備](https://docs.live2d.com/cubism-editor-tutorials/xy/)、[回転デフォーマ](https://docs.live2d.com/cubism-editor-manual/making-and-rotation-of-rotationdeformer/)、[ワープデフォーマ](https://docs.live2d.com/cubism-editor-manual/making-and-placement-of-warp-deformer/)を参照。[親子関係・パラメータ・分割数](preview/tree.csv)は設定時の記録。回転36、ワープ34。回転型の骨盤では重心移動に合わせて支点を平行移動する。

- 接地側の脚・靴・スカートは Ground、骨盤と胴の回転の下に呼吸とお辞儀の Chest。上腕→肘→手首、袖の曲がり、肩・襟の方向補正、首の追従を分離。リボンの結び目はシャツ、輪と垂れは左右別の回転・曲がり。
- Neck で頭の傾きZ、FaceXY で顔の左右と上下およびお辞儀。目、眉、鼻、口、顔の輪郭と耳は同じFaceXYの子。頭頂以外の髪23枚は首の下で各根元を回してから、顔向きと揺れを同じワープで評価する。FaceXYの子に毛束の回転を置く試作では、方向転換時に頭頂との間が開いたため順序を変更した。
- PSDのL/Rは画面基準、腕と目の入力は本人基準。閉眼、視線、開口、口角、眉を独立して設定。ParamReveal は額・胸・前立てと眉の補助層を手動確認する入力。通常は0。揺れは動作用の Hair と Ribbon のカーブで制御しており、実時間の物理演算は未設定。

## 待機と動作の検証

CMO3を保存後に再読込してMOC3を書き出した。Cubism Coreの頂点、描画順、透明度を使い、リポジトリのソフトウェア描画で検査。640×1024、背景RGB (244,245,248)、呼吸0・無表情。比較画像右は絶対差を20倍表示。[計測結果](preview/comparison.json) ／ [座標表](preview/landmarks.csv) ／ [通常表示](preview/rest.png)

| 観測点 | 全身原画v3 | モデル |
|---|---:|---:|
| 頭頂 / 顎先 / 口 / 靴底のy | 51 / 202 / 181 / 981 | 51 / 202 / 181 / 981 |
| 中央の前髪の先端 (x,y) | 314.5,152 | 314.5,152 |
| 鼻の陰線 (x,y) | 322,169.5 | 322,169.5 |
| 画面左の虹彩重心 (x,y) | 300.06,149.25 | 300.12,149.20 |
| 画面右の虹彩重心 (x,y) | 344.98,149.12 | 344.98,149.12 |
| 頬の幅 y=175 / リボンの幅 | 65 / 68 | 65 / 68 |

原画とモデルの全画面RGB平均絶対差は0.0971、最大11、変化64,385画素。顔と両目の検査枠では最大2。補完表示済みPSD合成とモデルの平均差は0.00963、最大4。半透明の下地、追加の裏地や描画時の丸めを含む。計測は完全一致を意味しない。

[角度比較](preview/angles.png) ／ [各メッシュの中心と不透明度](preview/probe.csv) ／ [表情](preview/expressions.png) ／ [動作一覧](preview/actions.png) ／ [再生検査](preview/checks.json) ／ [関節の抜粋](preview/joints.png)

Xは−16から＋16まで4刻み、Y・Zは各±7、斜め2方向の計15姿勢を検査。元の131枚のIDと初期表示状態、各軸単独で両目・両眉・鼻・上唇・両耳の頂点平均位置が変化することを確認。各動作と呼吸の開始・終了一致、全567フレームの通し動画のデコード、ZIPの全ファイルと[ランタイム](preview/runtime.sha256)の一致を確認。キー1〜4、F7、F8で単独動作、F9で通し、F1〜F6で表情。

動作時は毛束間、後ろ髪と袖の外側、顎下などに細線や小さな切れ目が残る。特に手振りで肩が大きく動くと袖のつなぎに差が見える。今回の原画照合は正面待機が対象。Windows版VTube Studio実機、カメラ、マイク、物理演算、全動作の原画照合は未検証。

## 再生成

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（未作成の外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、psd-tools、メイリオが必要。開発版のCMO3、runtime、検査データとZIPを更新する。Cubismライブラリは同梱しない。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3とフェーズ3の補完素材をモデル化。後ろ髪の奥面の生成経緯は素材分け・補完PSDの記録を参照。

[全567コマの原画比較と切替検査](preview/frame-audit/README.md) ／ [フレーム比較画面](preview/frame-audit/index.html)

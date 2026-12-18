# 瀬尾凪 v195　顔の追従と確認モーションの照合

2026-12-18。全身原画v3・フェーズ2.5。各版に保存したMOC3とテクスチャをCubism Coreで読み、同じ描画処理で640×960の圧縮前RGBを比較した。VTube Studio本体、カメラ、マイク、Cubism Editorの編集画面は今回の検証に含まない。

## 1　正面で上下と傾きが動かなくなる版

[3版比較](axes.png) ／ [各版の変化画素数](axes.csv)

角度X・Y・Zを0にしてほかの値をモデル初期値に置き、YとZを一つずつ±7に変更。対照としてXのみ＋12も入力。各版内でRGBのいずれかが変化した画素を全画面で数えた。版同士の画素差や移動距離ではない。

- v183はYとZ双方に反応し、v184〜195の全版で正面のY・Z各4条件とも変化ゼロ。Xは全版で反応。v195は正面でYまたはZのみ±30にしても同じだった。
- [v184の変更](../../../nagi-fullbody-new-art-v3-tracking-v184/source/prepare.py)で、上下・傾きの変形と、顔の絵・目眉口の間に1×1のワープ TurnLead が入った。外周の4頂点だけでは内側の局所変形を伝えられない可能性がある。未確定。まず補正値0のままこの段を外す場合と、変換の分割数を増やす場合を分けて比較する。首下端と襟を固定し、既存の左右往復を保てるかも確認する。
- [公式のワープデフォーマ](https://docs.live2d.com/cubism-editor-manual/making-and-placement-of-warp-deformer/)と[親子関係](https://docs.live2d.com/cubism-editor-manual/system-of-parent-child-relation/)を参照。Zの中間で縮む場合は[回転デフォーマ](https://docs.live2d.com/cubism-editor-manual/making-and-rotation-of-rotationdeformer/)と[拡張補間](https://docs.live2d.com/cubism-editor-manual/extended-interpolation/)を個別に試す。

## 2　左右往復を追従入力と比較

[同じ角度での3条件](inputs.png) ／ [確認モーション](../../runtime/motions/TurnCheck.motion3.json)

[検証処理](../../source/verify.py)で保存した単体97コマの入力を全て適用したAは既存の圧縮前描画と完全一致。Bは同じ入力のうちVTube Studio設定の出力先11個に限定。両目は開き、角度X以外の10入力は一定。CはBに ParamNagiLidStyle=1 を追加。各条件を別のモデル初期化から開始した。

- [目の計測](../../source/EyeGeometry.java)で左右の確認用白目、虹彩、まつ毛、縁、目尻の計10パーツを確認。Aで毎コマ少なくとも1つは表示、Bで全ての不透明度が全コマ0。通常用の目は表示される。CでもAとの画素差が97コマ全てに残った。正面で眉が二重に見える箇所や横向きで鼻の線の違いがある。目の切り替え、眉の下地、鼻の差し替え、前髪の追加分を順に分離して検証する。
- [口の比較](mouth.png)は閉口・正面のまま、ParamMouthForm と ParamMouthSmile を単独・同時に入力した結果。追従用の MouthSmile は前者を0〜0.85で駆動し、[笑顔表情](../../runtime/expressions/Smile.exp3.json)は後者に0.9を加算する。前者は主に幅、後者は口角に作用した。[公式の標準パラメータ](https://docs.live2d.com/cubism-editor-manual/standard-parameter-list/)に合わせて笑顔入力で口角が上がるようにし、表情と重ねた二重適用に注意する。

## 3　複合入力の確認

[108条件](all.png) ／ [閉眼・開口・Z＋7の拡大](xy05.png)

一覧は上から両目開き・閉口、両目閉じ・開口1、R閉じ・開口0.5、L閉じ・開口0.5。各段の左からZは0、−7、＋7。各ブロックの列はXが−16、0、＋16、行はYが＋7、0、−7。Z両端の36組はすべて一致。Y両端の36組は全画面で最大5画素、RGB各成分の差は最大1。上下や傾きに相当する動きを確認できなかった。

復旧後に[斜め方向のフォーム](https://docs.live2d.com/cubism-editor-manual/synthesize-corners/)と[親からはみ出した頂点](https://docs.live2d.com/cubism-editor-manual/convenient-function-deformer/)を確認する。v195のモデル設定に物理演算ファイルの参照はない。髪の遅れは顔向きの基本形状と分けて[物理演算](https://docs.live2d.com/cubism-editor-manual/physical-operation-setting/)の必要性を判断する。

画像は瀬尾凪（こまいろ日和・校内くらし試作部）の各開発版から描画し、切り出し・拡大・比較用の配置を行った。[CC BY 4.0](../../../../LICENSE.md) ／ [モデルの出典・クレジット](../../README.md)。

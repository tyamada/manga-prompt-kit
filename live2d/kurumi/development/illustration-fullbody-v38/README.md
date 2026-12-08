# 三輪くるみ 全身原画版 v38

v37のVTube Studio実機確認で見つかった隙間を対象にした開発版です。v38はCubism Coreで確認済みで、VTube Studioでの再生確認は今後行います。

- あいさつでは、右袖の付け根がブラウスに重なるように調整しました。
- 紹介では、右袖のひじで上下の布が重なる幅を広げました。
- おじぎでは、袖の付け根の重なりと、裾が脚にかかる幅を増やしました。

Cubism Coreで各動作を全身で比較しました。開始時と終了時の標準姿勢はv37・v38とも画素単位で一致しました。拡大比較では改善が見られますが、袖の細い境目が残るコマがあります。検証JSONの背景色画素は検査範囲の細い背景を拾う指標で、自然な輪郭も含みます。


- [全身の連続比較動画](preview/kurumi-v38-motion-comparison.mp4)
- [3動作の拡大比較](verification/motion-seams-before-after.jpg)
- [Cubism Coreの検証結果](verification/core-check.json)
- [VTube Studio用モデル](kurumi-illustration-v38-sdk50.zip)
- [Cubism Editor用CMO3](source/kurumi-illustration-v38-cmo3.zip)

VTube Studioでモデル一覧の「Import your own Model」から保存場所を開き、モデルZIPを展開してできる `kurumi-illustration-v38` フォルダーを配置します。編集する場合はCMO3のZIPを展開し、Cubism Editorで開きます。『ためし部』三輪くるみのキャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。[利用条件](LICENSE.md)

## 標準姿勢へ戻る区間の確認

各モーションの最後約1秒を24 fpsで比較しました。隣接コマでRGBのいずれかが18階調を超えて変化した画素を、胴体・袖・スカートを含む同一範囲で数えています。画素数は動作や原画の切り替えを含む変化の目安です。

| 動作 | v38で変化が最大の時刻 | 最大変化画素数 v37 → v38 |
|---|---:|---:|
| Wave | 2.917秒 | 28,958 → 29,321 |
| Palm | 4.042秒 | 34,467 → 34,248 |
| Bow | 3.042秒 | 169,464 → 174,727 |

3動作とも開始・終了の全身は各版内で画素単位で一致しました。Bowの3.000〜3.042秒は、立ち上がりとスカートの幅の切り替わりが同じコマで起きるため、戻りをなめらかにする際の優先確認箇所です。キャラクターと採用原画は、こまいろ日和 / Komairo Hiyori によるものです。

- [切り替え直前・直後と終了姿勢の比較](verification/return-transition-review.jpg)
- [計測結果](verification/return-transition-review.json)

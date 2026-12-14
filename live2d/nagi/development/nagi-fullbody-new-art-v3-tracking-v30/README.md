# 瀬尾凪 全身原画v3 表情・追従試作v30

[v29](../nagi-fullbody-new-art-v3-tracking-v29/)を保全し、1.70秒の「手振りのあいさつ」で前腕袖と手の接続を調整した。指先は原画04の輪郭と描線を使い、手のひらに向かって現行版の描線につないだ。前後のコマでは、それぞれの手の向きに合わせて輪郭を補間した。袖口は肌色の手首を保護し、上端の外側に残っていた段を行ごとの変形でならした。調整した範囲は1.60〜1.80秒の7コマ。

- [1.57〜1.97秒の全13コマと原画04の輪郭の重ね合わせ](preview/wave-04-overlays-157-197.jpg)
- [1.70秒の指先と袖口上端の拡大比較](preview/wave-04-tips-cuff-detail.jpg)
- [v29とv30の同じ画角の通し比較（無音）](preview/wave-v29-v30.mp4) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v30.model3.json)
- [指先・袖口・手首の測定](preview/wave-04-tips-cuff-verification.json) · [通し再生とほかの3動作の確認](preview/wave-return-verification.json)

1.70秒の原画04に対する平均輪郭差は、指の肌色領域で1.39 pxから1.27 px、袖口上端の周辺で4.14 pxから2.46 px。指先の描線は原画に近づき、袖口の側面はなだらかになった。手首と袖口が接する一箇所には小さな角が残る。袖口左側の行間の最大差は、指定範囲で3 pxから4 pxになった。原画04は1.70秒の照合姿勢。前後の重ね合わせは同じ画角で手の軌道を見るためのもの。

Cubism Coreで「あいさつ」を腕の上げ始めから待機への復帰まで全83コマ確認した。1.70秒の手首はv29と同じ (219, 301) px。1.57〜1.97秒で手首の測定差は最大0.5 px、指を含む手の中心の差は最大1.41 px。肩・上腕袖の輪郭マスクの差は1.70秒で0画素、比較区間全体で最大3画素。ほかの3動作の全272コマはv29と画素単位で一致した。VTube Studioでの再生は未確認。

## 再生成

1. [v29の再生成手順](../nagi-fullbody-new-art-v3-tracking-v29/#再生成)でv29の作業先を準備する。
2. `python source/prepare_wave_finger_tips.py <v29作業先> <v30作業先>` で入力を作る。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でv30を書き出す。Javaヒープに `-Xmx8g` を指定した。
4. [比較スクリプト](../nagi-fullbody-new-art-v3-tracking-v25/source/verify_wave_entry.py)に `<v30作業先> <Cubismのapp> --base <v29モデルのフォルダー> --target <v30モデルのフォルダー> --return-phase` を渡す。
5. `python source/verify_wave_finger_tips.py <v30作業先>` で重ね合わせと測定を再生成する。CMO3と確認用ZIPはv30の作業先に保存する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

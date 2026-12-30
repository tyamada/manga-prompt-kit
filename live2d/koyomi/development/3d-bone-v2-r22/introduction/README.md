# 小坂こよみ 3Dボーンv2 r22　横長の動作紹介（開発版）

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/introduction) · [制作時の配置を復元する手順](../../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

[紹介版](koyomi-3d-bone-v2-r22-introduction.mp4) は1280×720で、左に全身、右に表情と手元を表示。[構造比較版](koyomi-3d-bone-v2-r22-structure.mp4) は1920×1080で、左からLive2D、3D骨格、パーツとメッシュを表示。どちらも60 fps、942コマ、15.70秒。[全パーツ再制作版r22](../README.md)（開発時のモデル照合用IDはdde450d1） をCubism Coreで描画した。VTube Studioの録画ではない。

## 共通の時間軸

[全身原画修正版v24の紹介動画](../../art-revision-v24/introduction/README.md) の字幕・区間・音声を使用。モデル名を3Dボーンv2 r22に変更した。動作ファイルごとに割り込み用の先頭0.4秒を除き、収録用の自己紹介、手のひら返し、おじぎの順に再生。合間は終了姿勢を保持する。

| 動画上の秒 | 内容 |
|---|---|
| 0.00〜9.55 | 自己紹介。手振り、指立て、ガッツポーズ |
| 9.65〜12.35 | 手のひら返し |
| 12.65〜14.75 | おじぎ |
| 14.75〜15.25 | 修正版のおじぎ末尾の待機 |
| 15.25〜15.70 | 終了姿勢 |

## 構造比較版の見方

中央は工程2の推定骨格の73点を、奥行きが見えるように斜めから投影した。本人の右をコーラル、左を青緑で表示。頭部の曲線と胴の面は向きの補助線。原画から求めた関節軌道を同じ時刻で示しており、特に右腕の作画パーツには骨格だけでは決まらない動きがある。骨格と完成画の関節位置や手の形には差がある。

右は左と同じモデル更新から得た頂点、三角形、描画順、テクスチャと不透明度を使用。部位を色分けし、各パーツの絵の範囲にメッシュ線を表示。数値は描画対象のうち不透明度が0.001以上で画像に有効な画素を含むメッシュ数。背後に隠れる下地も数える。分母はモデル全体の705個のArtMesh。手を返す場面では袖口と前腕の布を個別に描画する。

## 照合と留意点

[照合結果](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/introduction/verification.json) と [各コマの動作・口の記録](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/introduction/frames.csv)。v24の音声を再エンコードせず使用し、両動画のAACと復号音声がそれぞれv24と同じSHA-256であることを確認。自己紹介の左右の開眼と口の入力はv24と照合。開口入力と口メッシュ高さの相関は同時刻で最大。紹介版は字幕帯を全コマで元映像と比較し、構造比較版は字幕の有無と表示時刻を検査した。

おじぎの袖のしわを切り替える番号は130まで逆戻りせずに進み、14.75秒で0に戻る。待機中は骨格の最終姿勢を保持する。モデル自体は変更していない。

[全942コマの手と口](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/3d-bone-v2-r22/introduction/hands.csv)で左右それぞれの手が常に1姿勢だけを表示し、指の半透明表示なし。口はOralの単独表示を維持。r22の手の切り替えの調整を反映した。中央の骨格は工程2の軌道を使用しており、r22で加えた指の変形は左右のLive2D表示で確認できる。

© 2026 こまいろ日和／校内くらし試作部。小坂こよみv24の紹介動画と3Dボーンv2 r22の独自素材を使用。映像部分は権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)。音声は **VOICEVOX:春日部つむぎ**（採用音声I）。音声はCC BY 4.0の対象外。[利用条件](../../../../koyomi-legacy.md#license)・[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

## 公開記録

2026-12-21 22:20 JST 記録。Takuma Yamada Apps の [全身紹介](https://www.youtube.com/watch?v=uSuVqWcUEx0) と [構造比較](https://www.youtube.com/watch?v=hkalMtR5zEk) は、YouTube Studioで両方の公開表示と、各視聴ページで再生が進むことを確認。両方とも子ども向けではない設定。続いて [@tyamada22 の案内](https://x.com/tyamada22/status/2135002341468504443) の送信完了とプロフィール上の両リンクを確認。

> 小坂こよみの「3Dボーンv2 r22」の動画2本を公開しました！
> 手振りから指立て、おじぎまで。指の絵を重ねずに、手の形の切り替えを調整しました。
>
> 全身と手元のアップ
> https://youtu.be/uSuVqWcUEx0
>
> 完成モデル・3D骨格・パーツの動きを3画面で比較
> https://youtu.be/hkalMtR5zEk
>
> #Live2D #小坂こよみ

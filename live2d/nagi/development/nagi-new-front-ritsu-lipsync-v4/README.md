# 瀬尾凪 新規正面モデルの波音リツ口パク v4

[Viewer用モデル](runtime/nagi-new-front-ritsu-lipsync-v4.model3.json) · [口パクモーション](runtime/nagi-new-front-ritsu-lipsync-v4.motion3.json) · [編集元の口リグ v2](../nagi-new-front-mouth-rig-v2/)

[口パク v3](../nagi-new-front-ritsu-lipsync-v3/)を基に、隣り合う異なる母音のうち、推定境界の前後で音量が確認できた6箇所で、口幅と開きの補間を調整しました。「え→お」「う→い」などを対象に、母音の口形に合わせて横幅の違いを少し強めています。[区間・開閉・口幅の比較表](vowel-transitions.csv)音声とモーションの長さは約13.003秒です。[全フレーズ確認版と発音境界](../front-separation/nagi-narration-v2-accent-v3-full-sync/)

Cubism Viewer 5.3.05でモデルを開き、motions → Narration のモーションを選択して再生します。音声を合わせる場合は、モーションにローカルのアクセント試聴版3のWAVを指定してください。音声を割り当てた状態で再生し、再生中の口形と終端の閉口を目視確認しました。口形は既存の推定発音境界を基に調整しました。発音ごとの聴き合わせは未実施です。休止中の閉口と、v3で調整した子音の口形を引き継いでいます。

確認に使用した音声は **VOICEVOX:波音リツ** です。[波音リツの音声利用規約](https://voicevox.hiroshiba.jp/product/namine_ritsu/) · [モデル素材の利用条件](../../LICENSE.md)

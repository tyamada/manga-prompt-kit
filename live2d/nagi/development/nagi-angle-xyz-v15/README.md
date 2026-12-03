# 瀬尾凪 顔角度XYZ v15

[紹介ショート用 model3.json](runtime/nagi-angle-xyz-v15.model3.json) · [編集用CMO3](nagi-angle-xyz-v15.cmo3) · [顔角度XYZ v14](../nagi-angle-xyz-v14/)

呼吸パラメータ `ParamBreath` に 0・0.5・1 の変形キーを設定しました。吸うと胸元とリボンがわずかに持ち上がり、吐くと元に戻ります。既存の `AngleNarration` と `TempleOverlapCheck` に呼吸カーブを追加し、待機用に約4.4秒の `BreathLoop` を同梱しました。

Cubism Viewer 5.3.05で呼吸単体とナレーションを再生しました。Cubism Coreで顔角度・まばたき・口の開きと呼吸の組み合わせを確認しました。ショートへ組み込む場合は `runtime/` をフォルダーごと移してください。

[音声合成クエリ](narration-v2-accent-preview-3-query.json)を使う場合の音声クレジットは **VOICEVOX:波音リツ** です。[波音リツの利用規約](https://www.canon-voice.com/terms/) · [モデル素材の利用条件](../../LICENSE.md)

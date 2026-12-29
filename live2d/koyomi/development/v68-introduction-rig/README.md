# 小坂こよみ Live2D v68 紹介ショート用の表情と体の傾き

`fc06d69` の [v67](../v67-breathing/README.md) を基にした開発版です。右の笑い目は既存の専用画を右専用の操作に割り当て、浅い笑顔では開口をわずかに狭めます。体の傾きは肩・胸元を中心に効かせ、頭と首の上端を固定し、腰から下にかけて弱めます。

- [復元して起動する](#復元して起動する)
- Cubism編集データ（`koyomi-v68.cmo3`）
- 同画角・同音声の比較試写（`preview/koyomi-v67-v68-comparison.mp4`）（左 v67、右 v68）
- 正面・左右の軽い斜め（`preview/combination-check.jpg`）・右45度・中間・右80度（`preview/profile-check.jpg`）・測定結果（`verification.json`）

## 復元して起動する

この手順はv68の元データをお持ちの方向けです。このページにモデル本体や検証素材は同梱していません。手元の `runtime` に `koyomi-v68.model3.json` と `koyomi-v68.moc3` を用意してください。次の手順で2件をコピーし、[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/tree/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff)から呼吸・テクスチャ・表示情報・物理設定の4件を元の名前で復元します。

このREADMEがあるフォルダーで次のコマンドを実行します。両リポジトリは同じ親フォルダーに置く想定です。別の場所にある場合は第1引数を変更してください。第2引数はまだ存在しない出力先です。

```bash
python3 - ../../../../../koyomi-live2d "$HOME/koyomi-v68-restored" <<'PY'
from pathlib import Path
import hashlib, subprocess, sys

repo, dest = map(Path, sys.argv[1:])
revision = "57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff"
sources = {
    "breathing.motion3.json": [
        "development/v69-smile-blink/runtime/breathing.motion3.json",
        "0e582b182d58993a5a3670982340985827a0465b774dc953b212a25a873e09a1"
    ],
    "koyomi-v68.2048/texture_00.png": [
        "development/v66-profile-runtime/runtime/koyomi-v65.2048/texture_00.png",
        "2b3e6c9b89ca49937519b37e64e84c47bb7fc6662dae251abd88fc5c1367a1d3"
    ],
    "koyomi-v68.cdi3.json": [
        "development/v69-smile-blink/runtime/koyomi-v69.cdi3.json",
        "d2baf3c2ddcf2f230d070598b0724bfc5361ea752f2e5db034745ffe5e96a317"
    ],
    "koyomi-v68.moc3": [
        "live2d/koyomi/development/v68-introduction-rig/runtime/koyomi-v68.moc3",
        "00511a7667a938017da4d1cae04f9d1ab75f1f6e0125ba01c87d24c98a8c9108"
    ],
    "koyomi-v68.model3.json": [
        "live2d/koyomi/development/v68-introduction-rig/runtime/koyomi-v68.model3.json",
        "01797ded8f96e8a64b59d2fa21191180f6218b07ee38a14b2867af4714f46d2c"
    ],
    "koyomi-v68.physics3.json": [
        "development/v40-right80-switching/runtime/koyomi.physics3.json",
        "845a8490d16d6ebabde515df8e22eb0ad3168a9fdf6e7cee4d372ffdbb887af0"
    ]
}
data = {}
for name, (path, digest) in sources.items():
    if path.startswith("live2d/"):
        content = (Path("runtime") / name).read_bytes()
    else:
        content = subprocess.check_output(["git", "-C", repo, "show", revision + ":" + path])
    if hashlib.sha256(content).hexdigest() != digest:
        raise SystemExit(f"照合不一致 {name}")
    data[name] = content

dest.mkdir(parents=True, exist_ok=False)
for name, content in data.items():
    file = dest / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(content)
    if file.read_bytes() != content:
        raise SystemExit(f"書き込み不一致 {name}")
print(dest / "koyomi-v68.model3.json")
PY
```

最後に表示された `koyomi-v68-restored/koyomi-v68.model3.json` をCubism Viewerで開き、`motions → Breathing → breathing.motion3.json` を再生します。復元した6件は同じ階層のまま使ってください。照合に失敗した場合は出力を使用せず、取得元の版とファイルを確認してください。

## 操作と検証

| パラメータ | 既定値 | 紹介ショートでの目安 |
| --- | ---: | --- |
| `ParamEyeRSmile` | 0 | 0.25〜0.65で軽い笑顔。0〜1で調整可能 |
| `ParamEyeLSmile` | 0 | 既存の制御を維持。笑って閉じる演技では0〜1を開閉と組み合わせる |
| `ParamBodyAngleZ` | 0 | −2.5〜+2.5。モデル範囲は−5〜+5 |
| `ParamBreath` | 0 | 0〜1。v67の4秒周期を維持 |

Cubism Coreで顔X 0・±8度と右45度・中間・右80度に、体の傾き、半目と閉眼、両方向の視線、発話口、髪揺れ、呼吸の山と谷を重ねて360通りを確認しました。まばたきによる虹彩と瞳孔の幅・高さの差は原画座標で0.001ピクセル未満で、閉眼時は白目と虹彩が非表示になります。体の傾きによる頭部の頂点移動は0ピクセルでした。既存のパラメータID・範囲・既定値、まばたきと口パクの指定、テクスチャと物理演算を保持しています。

比較試写は12秒間の抜粋です。同じ春日部つむぎの音声から同じ時刻の開口値を求め、双方のモデルに適用して作成しました。閉じかけの一部では、既存の左目の開閉線と笑い目の線の重なりが残ります。復元後にCubism Viewer 5.3.05で呼吸の再生を確認しました。配信アプリでの再生、推奨する体の傾き範囲外の組み合わせ、大きく横を向いたときに使う専用の目への右笑い目の追加は未検証です。右の大きな横向きでは既存の専用の目と切り替えを使用します。

独自素材と比較試写の映像は、権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) です。試写の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

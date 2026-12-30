# 小坂こよみ Live2D v68 紹介ショート用の表情と体の傾き

`fc06d69` の [v67](../v67-breathing/README.md) を基にした開発版です。右の笑い目は既存の専用画を右専用の操作に割り当て、浅い笑顔では開口をわずかに狭めます。体の傾きは肩・胸元を中心に効かせ、頭と首の上端を固定し、腰から下にかけて弱めます。

- [復元して起動する](#復元して起動する)
- 編集原本 `koyomi-v68.cmo3`（手元で保管）
- [同画角・同音声の比較試写](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/preview/koyomi-v67-v68-comparison.mp4)（左 v67、右 v68）
- [正面・左右の軽い斜め](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/preview/combination-check.jpg)・[右45度・中間・右80度](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/preview/profile-check.jpg)・[測定結果](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/verification.json)

## 復元して起動する

新公開元の[固定版](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/runtime)に[モデル定義](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/runtime/koyomi-v68.model3.json)・[MOC3](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/v68-introduction-rig/runtime/koyomi-v68.moc3)を含む実行用の6件が揃っています。新公開元のリポジトリを取得し、次のコマンドで指定版の `runtime` を新しいフォルダーに取り出します。編集用CMO3は別管理です。

GitとPython 3を使います。新公開元の固定コミットを含むリポジトリを用意し、このREADMEのあるフォルダーで実行してください。次の例は両リポジトリが同じ親フォルダーにある場合です。固定版のルート照合表と実行用ファイルをGitから直接読み取るので、作業中のブランチを切り替える必要はありません。第1引数には新公開元のローカルリポジトリ、第2引数には未作成の出力先を指定します。

```bash
python3 - ../../../../../koyomi-live2d "$HOME/koyomi-v68-restored" <<'PY'
from pathlib import Path
import hashlib, subprocess, sys

repo, dest = map(Path, sys.argv[1:])
revision = "4ccb142e614e88d186bb8a478864b0af7d8d6ba8"
prefix = "development/v68-introduction-rig/runtime/"
data = {}
checks = subprocess.check_output(["git", "-C", repo, "show", revision + ":SHA256SUMS"])
if hashlib.sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の照合表が一致しません")
for line in checks.decode("utf-8").splitlines():
    digest, path = line.split("  ", 1)
    if not path.startswith(prefix):
        continue
    name = path[len(prefix):]
    if Path(name).is_absolute() or ".." in Path(name).parts:
        raise SystemExit("不正な出力先")
    content = subprocess.check_output(["git", "-C", repo, "show", revision + ":" + path])
    if hashlib.sha256(content).hexdigest() != digest:
        raise SystemExit(f"照合不一致 {name}")
    data[name] = content

if len(data) != 6:
    raise SystemExit("実行用ファイルの不足")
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

## 移行先のファイル照合

上の復元処理では、実行に必要な6件だけを照合して取り出します。比較動画1件、確認画像2件、測定結果1件も含めて確認するには、[新公開元の固定版](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8)を展開し、[SHA256SUMS](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) があるルートで次を実行してください。個別に取得した場合も、固定版の照合表と `development/v68-introduction-rig/` 以下の階層を保ってください。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

checks = Path("SHA256SUMS").read_bytes()
if sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の SHA256SUMS を使用してください")
prefix = "development/v68-introduction-rig/"
targets = {}
for line in checks.decode("utf-8").splitlines():
    digest, name = line.split("  ", 1)
    if name.startswith(prefix) and name != prefix + "README.md":
        targets[name] = digest
if len(targets) != 10:
    raise SystemExit("照合対象が10件そろっていません")
for name, digest in targets.items():
    path = Path(name)
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"ファイルがないか、内容が一致しません　{name}")
    print("OK", name)
PY
```

`OK` が10件表示されれば一致です。照合表が一致しない場合は、取得したファイルと照合表の両方が同じ固定版（`4ccb142`）か確認してください。

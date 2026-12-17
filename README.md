# ComfyUI-MiniMax-H3-Integrated

**Integrated custom nodes for MiniMax H3 – All-in-One Video Studio V2**

MiniMax H3の4つの動画生成方式を統合したComfyUIワークフロー向けの独自カスタムノードです。

This package provides the Scene Editor, workflow routing, Clip/Part controls, audio alignment, low-RAM video joining, Face Refine controls and resolution tools. Install it as a single custom-node directory. Third-party nodes and model weights are not included.

ワークフロー本体は別途配布する **MiniMax H3 – All-in-One Video Studio V2.json** を使用してください。

## Features / 主な機能

- REF2VA / T2VA / I2VA / FLF2VAの自動切り替え
- H3 Scene Editorによるプロジェクト・Clip設定の管理
- 最大7Clipの連続生成、動画尺の計画、Part NEW / CONTINUE制御
- 映像・音声のMotion Context引き継ぎに必要な補助処理
- 長尺動画向けの省メモリClip連結と音声同期
- Clip CrossFadeのAUTO / ON / OFF切り替え
- Face Refineの自動バイパス、補正対象選択、顔サイズ判定、SAM3マスク生成の高速化
- Latent Upscale / Pass2、RTX VSR、Audio Refineのワークフロー制御
- H3 Resolution & Scale Calculator（解像度・倍率の計算と逆算）
- Light Audio Finishによる軽い音声後処理

## Installation / 導入

MiniMax H3、SAM3、Model Sparse Attentionに対応したComfyUI本体を使用してください。

### New installation / 新規導入

ComfyUIが使用するPython環境を有効にしてから、ComfyUIの `custom_nodes` フォルダで実行します。

```bash
git clone https://github.com/fukkun2705-commits/ComfyUI-MiniMax-H3-Integrated.git
python -m pip install -r ComfyUI-MiniMax-H3-Integrated/requirements.txt
```

本パッケージの requirements.txt で指定する追加依存パッケージは `ultralytics` です。ComfyUIの既存環境で使用するPyTorch、NumPy、OpenCV、Pillow等も必要です。Light Audio Finishを使う場合はSciPyが必要です。既に導入されていれば再インストールは不要です。不足している場合のみ、ComfyUIが使用するPython環境で導入してください。

```bash
python -m pip install scipy
```

Stability Matrix、Portable版、単体インストールのいずれでも、システムのPythonではなく、対象のComfyUIが実際に使用するPython環境で実行してください。

### Existing installation / 導入済みの場合

すでに同じリポジトリをGit cloneで導入済みの場合は、ComfyUIを終了してから更新します。再度cloneする必要はありません。

```bash
cd ComfyUI-MiniMax-H3-Integrated
git pull
python -m pip install -r requirements.txt
```

最初の `cd` はComfyUIの `custom_nodes` フォルダから実行する想定です。ローカルで変更しているファイルがある場合は、更新前にバックアップしてください。ZIP等で手動導入した場合は、既存のフォルダをバックアップし、最新版の同名フォルダに置き換えてください。

旧独立版の `ComfyUI-H3-Integrated-Scene`、`ComfyUI-H3-Integrated-ClipPart`、`ComfyUI-H3-Integrated-Audio`、`ComfyUI-H3-Integrated-Enhancement`、その他同一ノードIDを登録する旧独立版を併用している場合は、重複するものだけを `custom_nodes` の外へ移動してください。旧版がない方はこの作業は不要です。

## V2 workflow dependencies / V2ワークフローの依存ノード

V2ワークフローを使用する場合、本パッケージを含めて以下の8種類のカスタムノードを導入してください。使用機能をOFFにしても、ワークフローにノードが残っているため原則として導入が必要です。

### ComfyUI Managerからインストール

| Custom node | Purpose / 用途 |
|---|---|
| [ComfyUI-KJNodes](https://github.com/kijai/ComfyUI-KJNodes) | Set/Get、共通設定値の受け渡し等 |
| [ComfyUI-DaSiWa-Nodes](https://github.com/darksidewalker/ComfyUI-DaSiWa-Nodes) | 2D Latent Upscale + Pass2（検証環境：0.5.72） |
| [ComfyUI_Nvidia_VFX_Nodes](https://github.com/Comfy-Org/ComfyUI_Nvidia_VFX_Nodes) | RTX Video Super Resolution（NVIDIA RTX GPUが必要） |

### 手動インストール / Git clone

| Custom node | Purpose / 用途 |
|---|---|
| ComfyUI-MiniMax-H3-Integrated（本リポジトリ） | Scene Editor、統合制御、Clip・Part補助処理 |
| [ComfyUI-H3-Motion-Context-MultiRef](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef) | 映像・音声のMotion Context |
| [ComfyUI-H3-FaceRefine](https://github.com/Carasibana/ComfyUI-H3-FaceRefine) | 顔検出・追跡・クロップ・合成 |
| [ComfyUI-H3-AudioRefine](https://github.com/Adudeguyman/ComfyUI-H3-AudioRefine) | 音声追加補正 |
| [ComfyUI-H3-FaceRefine-Plus](https://github.com/AnniCodex/ComfyUI-H3-FaceRefine-Plus) | SAM3顔マスクを利用した補正（検証環境：0.2.0） |

各配布元のREADMEに従い、必要な依存パッケージを導入してください。

V2の標準構成には専用3D Latent Upscalerノードや別途のComfyUI-sol-attnパッケージは不要です。過去のワークフロー用ノードIDは互換性のため残しています。

## Models / モデル

モデル本体は同梱していません。ワークフロー内の **Model Links** およびモデル配置手順に従って取得・配置してください。

主な追加モデル：

| Model | Directory (relative to ComfyUI/models) |
|---|---|
| minimax_h3_latent_upscaler_2d_conv_v1_fp16.safetensors | latent_upscale_models/ |
| sam3.1_multiplex_fp16.safetensors | checkpoints/ |
| face_yolov8m.pt | ultralytics/bbox/ |
| person_yolov8m-seg.pt | ultralytics/segm/ |

共有モデルフォルダを使用している場合は、そのComfyUIから参照可能な配置先を使用してください。

## Clip CrossFade

Clip境界の映像ブレンドを調整します。デフォルトは **AUTO** です。

| Generation mode | AUTO | ON | OFF |
|---|---|---|---|
| REF2VA | ON | ON | OFF |
| T2VA | OFF | ON | OFF |
| I2VA | OFF | ON | OFF |
| FLF2VA | ON | ON | OFF |

AUTOは生成方式に応じた切り替えであり、ゴーストを自動検出する機能ではありません。題材に応じてON/OFFを変更できます。22フレームのMotion Context、音声連結、Part間の連携設定は変更しません。

## Operation / 使用方法

1. 全ての必須カスタムノードを導入し、ComfyUIを再起動します。
2. 起動ログにIMPORT FAILEDがないことを確認します。
3. V2ワークフローを読み込み、Missing Nodeがないことを確認します。
4. ワークフロー内の操作手順に従ってH3 Scene Editorを開き、プロジェクトを作成します。
5. Scene Project JSON Pathとモデルローダーを設定して生成します。

Part1をNEWで生成するときは前PartのMP4パスは空欄で構いません。Part2以降をCONTINUEで生成するときは直前のPartで生成されたMP4ファイルのパスを手動で設定してください。

## Validation / 検証環境

- Windows / Stability Matrix / ComfyUI
- NVIDIA GeForce RTX 3060 12GB
- System RAM: 64GB

開発中に4つの生成方式、Clip・Part間の連携、アップスケール、Face Refine等を検証しています。T2VAのClip CrossFade ON/OFF比較も実施しています。画質・処理時間・連結の自然さは題材、設定、GPU、ComfyUIのバージョン等によって異なり、全ての組み合わせでの動作を保証するものではありません。

## License

MIT — see [LICENSE](LICENSE).

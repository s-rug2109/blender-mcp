# AWS IoT TwinMaker 3Dモデル生成ツール

このプロジェクトは、AWS IoT TwinMakerのエンティティ構造に基づいて、Blenderで3Dモデルを生成し、全エンティティをGLBファイルのオブジェクト名として紐づけるツールです。

## 概要

`building_structure.json`に定義された341個のエンティティを、3Dモデル（GLB形式）のオブジェクト名として完全に紐づけます。

## エンティティ構造

| カテゴリ | component_type_id | 数 |
|---------|-------------------|---|
| Site | Site | 1 |
| Building | Building | 1 |
| Level | Level | 3 |
| Space | Space | 15 |
| 環境センサー（複合型） | dtmi_sbco_equipment_EnvironmentalSensor_ENV_MULTI_01_1 | 15 |
| 温度センサー | dtmi_sbco_equipment_EnvironmentalSensor_TEMP_ONLY_01_1 | 17 |
| ダウンライト20W | dtmi_sbco_equipment_LightingFixture_LED_DL_20W_1 | 5 |
| パネルライト40W | dtmi_sbco_equipment_LightingFixture_LED_PNL_40W_1 | 19 |
| パネルライト60W | dtmi_sbco_equipment_LightingFixture_LED_PNL_60W_1 | 3 |
| エアコン28GV | dtmi_sbco_equipment_PackageAirConditioner_PAC_28GV_1 | 12 |
| エアコン56GV | dtmi_sbco_equipment_PackageAirConditioner_PAC_56GV_1 | 3 |
| **非Pointエンティティ小計** | | **94** |
| データポイント | Point | 247 |
| **合計** | | **341** |

## 出力ファイル

- `building_model_all_entities.glb` - 全341個のentity_idが3Dオブジェクトとして紐づけられたGLBファイル

## スクリプト

`scripts/`フォルダに以下のスクリプトが含まれています：

| スクリプト | 説明 |
|-----------|------|
| `add_point_entities.py` | Pointエンティティ（247個）を3Dモデルに追加 |
| `rename_objects_complete.py` | 非Pointエンティティ（94個）のオブジェクト名をリネーム |
| `verify_glb.py` | GLBファイルのentity_id網羅率を検証 |
| `create_building_from_json.py` | JSONからビルモデルを生成 |
| `dump_twinmaker.py` | TwinMakerエンティティをダンプ |

## 使用方法

### 前提条件

- Blender 4.0以上
- Python 3.11以上
- uv（Pythonパッケージマネージャー）

### セットアップ

```bash
# 依存関係のインストール
uv sync

# Blenderアドオンのインストール
# addon.pyをBlenderのアドオンフォルダにコピー
```

### 実行

```bash
# Blenderを起動し、アドオンを有効化してからスクリプトを実行
uv run python scripts/add_point_entities.py
```

## データファイル

- `building_structure.json` - TwinMakerエンティティ構造定義（341エンティティ）
- `twinmaker_entities.json` - TwinMakerエンティティデータ
- `twinmaker_all_entities.json` - 全TwinMakerエンティティデータ

## ライセンス

MITライセンス
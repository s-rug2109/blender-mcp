#!/usr/bin/env python3
"""
AWS IoT TwinMakerからデジタルツインモデルをダンプするスクリプト
"""
import subprocess
import json
import os

WORKSPACE_ID = "smart-building-data-model-auto-generat-twinmaker"
REGION = "ap-northeast-1"

def run_aws_command(command):
    """AWS CLIコマンドを実行"""
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return None
    return json.loads(result.stdout)

def get_all_entities():
    """全てのエンティティを取得"""
    all_entities = []
    next_token = None
    
    while True:
        cmd = f"aws iottwinmaker list-entities --workspace-id {WORKSPACE_ID} --region {REGION}"
        if next_token:
            cmd += f" --next-token '{next_token}'"
        
        result = run_aws_command(cmd)
        if not result:
            break
        
        entities = result.get('entitySummaries', [])
        all_entities.extend(entities)
        print(f"取得済みエンティティ数: {len(all_entities)}")
        
        next_token = result.get('nextToken')
        if not next_token:
            break
    
    return all_entities

def get_entity_details(entity_id):
    """エンティティの詳細情報を取得"""
    cmd = f"aws iottwinmaker get-entity --workspace-id {WORKSPACE_ID} --entity-id {entity_id} --region {REGION}"
    return run_aws_command(cmd)

def analyze_building_structure(entities):
    """建物の構造を分析"""
    structure = {
        'sites': [],
        'buildings': [],
        'levels': [],
        'rooms': [],
        'equipment': {
            'sensors': [],
            'lighting': [],
            'pac': [],  # Package Air Conditioner
            'card_readers': [],
            'door_sensors': []
        }
    }
    
    for entity in entities:
        entity_id = entity['entityId']
        entity_name = entity['entityName']
        parent_id = entity.get('parentEntityId', '')
        
        if entity_id.startswith('site_'):
            structure['sites'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('building_'):
            structure['buildings'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('level_'):
            structure['levels'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('room_'):
            structure['rooms'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('sensor_') and not '_' in entity_id[7:]:
            structure['equipment']['sensors'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('lighting_') and not '_' in entity_id[9:]:
            structure['equipment']['lighting'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('pac_') and not '_' in entity_id[4:]:
            structure['equipment']['pac'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('card_reader_') and not entity_id.endswith('_auth'):
            structure['equipment']['card_readers'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
        elif entity_id.startswith('door_sensor_') and not entity_id.endswith('_status'):
            structure['equipment']['door_sensors'].append({
                'id': entity_id,
                'name': entity_name,
                'parent': parent_id
            })
    
    return structure

def print_building_structure(structure):
    """建物構造を表示"""
    print("\n" + "="*60)
    print("建物構造の分析結果")
    print("="*60)
    
    print("\n【サイト】")
    for site in structure['sites']:
        print(f"  - {site['name']} ({site['id']})")
    
    print("\n【建物】")
    for building in structure['buildings']:
        print(f"  - {building['name']} ({building['id']})")
    
    print("\n【フロア】")
    for level in sorted(structure['levels'], key=lambda x: x['id']):
        print(f"  - {level['name']} ({level['id']})")
    
    print("\n【部屋】")
    # フロアごとにグループ化
    rooms_by_floor = {}
    for room in structure['rooms']:
        floor = room['parent']
        if floor not in rooms_by_floor:
            rooms_by_floor[floor] = []
        rooms_by_floor[floor].append(room)
    
    for floor in sorted(rooms_by_floor.keys()):
        print(f"\n  {floor}:")
        for room in sorted(rooms_by_floor[floor], key=lambda x: x['id']):
            print(f"    - {room['name']} ({room['id']})")
    
    print("\n【設備機器】")
    print(f"  センサー: {len(structure['equipment']['sensors'])}台")
    print(f"  照明: {len(structure['equipment']['lighting'])}台")
    print(f"  エアコン: {len(structure['equipment']['pac'])}台")
    print(f"  カードリーダー: {len(structure['equipment']['card_readers'])}台")
    print(f"  ドアセンサー: {len(structure['equipment']['door_sensors'])}台")

def main():
    print("AWS IoT TwinMakerからデータをダンプ中...")
    
    # 既存のファイルを読み込むか、新規取得
    if os.path.exists('twinmaker_entities.json'):
        print("既存のエンティティファイルを読み込み中...")
        with open('twinmaker_entities.json', 'r') as f:
            data = json.load(f)
        entities = data.get('entitySummaries', [])
        
        # nextTokenがある場合は追加取得
        next_token = data.get('nextToken')
        if next_token:
            print("追加のエンティティを取得中...")
            while next_token:
                cmd = f"aws iottwinmaker list-entities --workspace-id {WORKSPACE_ID} --region {REGION} --next-token '{next_token}'"
                result = run_aws_command(cmd)
                if not result:
                    break
                entities.extend(result.get('entitySummaries', []))
                print(f"取得済みエンティティ数: {len(entities)}")
                next_token = result.get('nextToken')
    else:
        entities = get_all_entities()
    
    print(f"\n総エンティティ数: {len(entities)}")
    
    # 全エンティティを保存
    with open('twinmaker_all_entities.json', 'w', encoding='utf-8') as f:
        json.dump({'entitySummaries': entities}, f, ensure_ascii=False, indent=2)
    print("全エンティティを twinmaker_all_entities.json に保存しました")
    
    # 建物構造を分析
    structure = analyze_building_structure(entities)
    
    # 構造を保存
    with open('building_structure.json', 'w', encoding='utf-8') as f:
        json.dump(structure, f, ensure_ascii=False, indent=2)
    print("建物構造を building_structure.json に保存しました")
    
    # 構造を表示
    print_building_structure(structure)
    
    return structure

if __name__ == '__main__':
    main()

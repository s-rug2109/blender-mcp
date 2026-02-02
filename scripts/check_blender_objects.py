#!/usr/bin/env python3
"""
Blenderのオブジェクト名とbuilding_structure.jsonのIDを比較するスクリプト
"""
import socket
import json

def send_command_to_blender(command_type, params=None):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(60)
        sock.connect(('localhost', 9876))
        command = {'type': command_type, 'params': params or {}}
        sock.sendall(json.dumps(command).encode('utf-8'))
        chunks = []
        while True:
            try:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
                try:
                    json.loads(b''.join(chunks).decode('utf-8'))
                    break
                except json.JSONDecodeError:
                    continue
            except socket.timeout:
                break
        sock.close()
        return json.loads(b''.join(chunks).decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

def check_objects():
    # Blenderからオブジェクト名を取得
    code = '''
import bpy
import json

# 全オブジェクト名を取得
object_names = [obj.name for obj in bpy.data.objects]
print(json.dumps(object_names, ensure_ascii=False))
'''
    result = send_command_to_blender('execute_code', {'code': code})
    
    if result.get('status') == 'success':
        # 結果からオブジェクト名を抽出
        output = result['result']['result']
        # JSON部分を抽出
        try:
            object_names = json.loads(output.strip())
        except:
            object_names = []
            for line in output.split('\n'):
                try:
                    object_names = json.loads(line)
                    break
                except:
                    continue
        
        # building_structure.jsonを読み込み
        with open('building_structure.json', 'r', encoding='utf-8') as f:
            building_data = json.load(f)
        
        # 期待されるID一覧を作成
        expected_ids = set()
        
        # サイト
        for site in building_data.get('sites', []):
            expected_ids.add(site['id'])
        
        # ビル
        for building in building_data.get('buildings', []):
            expected_ids.add(building['id'])
        
        # フロア
        for level in building_data.get('levels', []):
            expected_ids.add(level['id'])
        
        # 部屋
        for room in building_data.get('rooms', []):
            expected_ids.add(room['id'])
        
        # 設備
        equipment = building_data.get('equipment', {})
        for sensor in equipment.get('sensors', []):
            expected_ids.add(sensor['id'])
        for light in equipment.get('lighting', []):
            expected_ids.add(light['id'])
        for pac in equipment.get('pac', []):
            expected_ids.add(pac['id'])
        for card_reader in equipment.get('card_readers', []):
            expected_ids.add(card_reader['id'])
        for door_sensor in equipment.get('door_sensors', []):
            expected_ids.add(door_sensor['id'])
        
        # 比較
        blender_names = set(object_names)
        
        print("=" * 60)
        print("Blenderオブジェクト名 vs building_structure.json ID 比較")
        print("=" * 60)
        
        print(f"\n【building_structure.jsonのID数】: {len(expected_ids)}")
        print(f"【Blenderのオブジェクト数】: {len(blender_names)}")
        
        # 一致するID
        matching = expected_ids & blender_names
        print(f"\n【一致するID】: {len(matching)}")
        for id in sorted(matching):
            print(f"  ✓ {id}")
        
        # JSONにあるがBlenderにないID
        missing_in_blender = expected_ids - blender_names
        print(f"\n【JSONにあるがBlenderにないID】: {len(missing_in_blender)}")
        for id in sorted(missing_in_blender):
            print(f"  ✗ {id}")
        
        # Blenderにあるが関連するオブジェクト
        print(f"\n【Blenderの主要オブジェクト（JSONのIDに関連）】:")
        for name in sorted(blender_names):
            # room_, level_, sensor_, lighting_, pac_ などで始まるもの
            if any(name.startswith(prefix) for prefix in ['room_', 'level_', 'sensor_', 'lighting_', 'pac_', 'site_', 'building_']):
                print(f"  - {name}")
        
        return {
            'expected_ids': list(expected_ids),
            'blender_names': list(blender_names),
            'matching': list(matching),
            'missing_in_blender': list(missing_in_blender)
        }
    else:
        print(f"エラー: {result}")
        return None

if __name__ == '__main__':
    check_objects()
#!/usr/bin/env python3
"""
bop-buildingA-3dmodel.glbをインポートし、
building_structure.jsonのentity_idに合わせてオブジェクト名をリネームするスクリプト
"""
import socket
import json

def send_command_to_blender(code):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(120)
    sock.connect(('localhost', 9876))
    sock.sendall(json.dumps({'type': 'execute_code', 'params': {'code': code}}).encode())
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
            except:
                continue
        except:
            break
    sock.close()
    return b''.join(chunks).decode('utf-8')

code = """
import bpy
import json

# シーンをクリア
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# GLBをインポート
bpy.ops.import_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/bop-buildingA-3dmodel.glb')

# building_structure.jsonを読み込み
with open('/Users/takanoseiya/blender-mcp/building_structure.json', 'r', encoding='utf-8') as f:
    building_data = json.load(f)

# entity_idのリストを作成
entity_ids = set()
for item in building_data['items']:
    entity_ids.add(item['entity_id'])

print('=== オブジェクト名のリネーム ===')

# リネームマッピング
rename_map = {
    'Site': 'site_tokyo_001',
    'Foundation': 'building_A',
    'Slab_1F': 'level_1F',
    'Slab_2F': 'level_2F',
    'Slab_3F': 'level_3F',
}

# 部屋のフロアをroom_xxxにリネーム
for i in range(1, 7):
    rename_map[f'room_10{i}_floor'] = f'room_10{i}'
for i in range(1, 6):
    rename_map[f'room_20{i}_floor'] = f'room_20{i}'
for i in range(1, 5):
    rename_map[f'room_30{i}_floor'] = f'room_30{i}'

# センサーのリネーム（room_xxx_sensor -> sensor_xxx）
sensor_mapping = {
    'room_101_sensor': 'sensor_001',
    'room_102_sensor': 'sensor_003',
    'room_103_sensor': 'sensor_006',
    'room_104_sensor': 'sensor_007',
    'room_105_sensor': 'sensor_008',
    'room_106_sensor': 'sensor_012',
    'room_201_sensor': 'sensor_014',
    'room_202_sensor': 'sensor_017',
    'room_203_sensor': 'sensor_019',
    'room_204_sensor': 'sensor_021',
    'room_205_sensor': 'sensor_023',
    'room_301_sensor': 'sensor_025',
    'room_302_sensor': 'sensor_027',
    'room_303_sensor': 'sensor_028',
    'room_304_sensor': 'sensor_030',
}
rename_map.update(sensor_mapping)

# 照明のリネーム（room_xxx_led -> lighting_xxx）
lighting_mapping = {
    'room_101_led': 'lighting_001',
    'room_102_led': 'lighting_003',
    'room_103_led': 'lighting_006',
    'room_104_led': 'lighting_007',
    'room_105_led': 'lighting_008',
    'room_106_led': 'lighting_009',
    'room_201_led': 'lighting_010',
    'room_202_led': 'lighting_013',
    'room_203_led': 'lighting_015',
    'room_204_led': 'lighting_017',
    'room_205_led': 'lighting_019',
    'room_301_led': 'lighting_020',
    'room_302_led': 'lighting_023',
    'room_303_led': 'lighting_024',
    'room_304_led': 'lighting_026',
}
rename_map.update(lighting_mapping)

# エアコンのリネーム（room_xxx_ac -> pac_xxx）
pac_mapping = {
    'room_101_ac': 'pac_001',
    'room_102_ac': 'pac_002',
    'room_103_ac': 'pac_003',  # 存在しない場合はスキップ
    'room_104_ac': 'pac_004',  # 存在しない場合はスキップ
    'room_105_ac': 'pac_004',
    'room_106_ac': 'pac_006',
    'room_201_ac': 'pac_007',
    'room_202_ac': 'pac_010',
    'room_203_ac': 'pac_011',
    'room_204_ac': 'pac_012',
    'room_205_ac': 'pac_013',  # 存在しない場合はスキップ
    'room_301_ac': 'pac_013',
    'room_302_ac': 'pac_014',
    'room_303_ac': 'pac_015',
    'room_304_ac': 'pac_016',  # 存在しない場合はスキップ
}
rename_map.update(pac_mapping)

# リネーム実行
renamed_count = 0
for obj in bpy.data.objects:
    old_name = obj.name
    if old_name in rename_map:
        new_name = rename_map[old_name]
        if new_name in entity_ids:
            obj.name = new_name
            print(f'  {old_name} -> {new_name}')
            renamed_count += 1

print(f'\\nリネーム完了: {renamed_count}個')

# 一致確認
matched = []
for obj in bpy.data.objects:
    if obj.name in entity_ids:
        matched.append(obj.name)

print(f'\\nentity_idと一致するオブジェクト: {len(matched)}個')
for name in sorted(matched):
    print(f'  - {name}')

# エクスポート
bpy.ops.export_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/building_model_renamed.glb', export_format='GLB')
print('\\nエクスポート完了: building_model_renamed.glb')
"""

print(send_command_to_blender(code))
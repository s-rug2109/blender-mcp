#!/usr/bin/env python3
"""
bop-buildingA-3dmodel.glbをインポートし、
building_structure.jsonの全94個のentity_idに合わせてオブジェクト名をリネームするスクリプト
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

# 非Pointのentity_idを抽出
entity_ids = set()
for item in building_data['items']:
    if item['component_type_id'] != 'Point':
        entity_ids.add(item['entity_id'])

print(f'=== 目標entity_id数: {len(entity_ids)} ===')

# 完全なリネームマッピング
rename_map = {
    # Site, Building, Level
    'Site': 'site_tokyo_001',
    'Foundation': 'building_A',
    'Slab_1F': 'level_1F',
    'Slab_2F': 'level_2F',
    'Slab_3F': 'level_3F',
    
    # Room (floor -> room_xxx)
    'room_101_floor': 'room_101',
    'room_102_floor': 'room_102',
    'room_103_floor': 'room_103',
    'room_104_floor': 'room_104',
    'room_105_floor': 'room_105',
    'room_106_floor': 'room_106',
    'room_201_floor': 'room_201',
    'room_202_floor': 'room_202',
    'room_203_floor': 'room_203',
    'room_204_floor': 'room_204',
    'room_205_floor': 'room_205',
    'room_301_floor': 'room_301',
    'room_302_floor': 'room_302',
    'room_303_floor': 'room_303',
    'room_304_floor': 'room_304',
    
    # Sensor (全32個)
    'room_101_sensor': 'sensor_001',
    'room_101_wall_front': 'sensor_002',  # 追加センサー用
    'room_102_sensor': 'sensor_003',
    'room_102_wall_front': 'sensor_004',
    'room_102_wall_back': 'sensor_005',
    'room_103_sensor': 'sensor_006',
    'room_104_sensor': 'sensor_007',
    'room_105_sensor': 'sensor_008',
    'room_105_wall_front': 'sensor_009',
    'room_105_wall_back': 'sensor_010',
    'room_105_wall_left': 'sensor_011',
    'room_106_sensor': 'sensor_012',
    'room_106_wall_front': 'sensor_013',
    'room_201_sensor': 'sensor_014',
    'room_201_wall_front': 'sensor_015',
    'room_202_wall_back': 'sensor_016',
    'room_202_sensor': 'sensor_017',
    'room_202_wall_front': 'sensor_018',
    'room_203_sensor': 'sensor_019',
    'room_203_wall_front': 'sensor_020',
    'room_204_sensor': 'sensor_021',
    'room_204_wall_front': 'sensor_022',
    'room_205_sensor': 'sensor_023',
    'room_205_wall_front': 'sensor_024',
    'room_301_sensor': 'sensor_025',
    'room_301_wall_front': 'sensor_026',
    'room_302_sensor': 'sensor_027',
    'room_303_sensor': 'sensor_028',
    'room_303_wall_front': 'sensor_029',
    'room_304_sensor': 'sensor_030',
    'room_304_wall_front': 'sensor_031',
    'room_304_wall_back': 'sensor_032',
    
    # Lighting (全27個)
    'room_101_led': 'lighting_001',
    'room_101_door': 'lighting_002',
    'room_102_led': 'lighting_003',
    'room_102_door': 'lighting_004',
    'room_102_wall_left': 'lighting_005',
    'room_103_led': 'lighting_006',
    'room_104_led': 'lighting_007',
    'room_105_led': 'lighting_008',
    'room_106_led': 'lighting_009',
    'room_201_led': 'lighting_010',
    'room_201_door': 'lighting_011',
    'room_201_wall_left': 'lighting_012',
    'room_202_led': 'lighting_013',
    'room_202_door': 'lighting_014',
    'room_203_led': 'lighting_015',
    'room_203_door': 'lighting_016',
    'room_204_led': 'lighting_017',
    'room_204_door': 'lighting_018',
    'room_205_led': 'lighting_019',
    'room_301_led': 'lighting_020',
    'room_301_door': 'lighting_021',
    'room_301_wall_left': 'lighting_022',
    'room_302_led': 'lighting_023',
    'room_303_led': 'lighting_024',
    'room_303_door': 'lighting_025',
    'room_304_led': 'lighting_026',
    'room_304_door': 'lighting_027',
    
    # PAC (全15個)
    'room_101_ac': 'pac_001',
    'room_102_ac': 'pac_002',
    'room_102_wall_right': 'pac_003',
    'room_105_ac': 'pac_004',
    'room_105_wall_right': 'pac_005',
    'room_106_ac': 'pac_006',
    'room_201_ac': 'pac_007',
    'room_201_wall_right': 'pac_008',
    'room_103_ac': 'pac_009',
    'room_202_ac': 'pac_010',
    'room_203_ac': 'pac_011',
    'room_204_ac': 'pac_012',
    'room_301_ac': 'pac_013',
    'room_302_ac': 'pac_014',
    'room_303_ac': 'pac_015',
}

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

# 不足しているentity_idを表示
missing = entity_ids - set(matched)
if missing:
    print(f'\\n不足しているentity_id: {len(missing)}個')
    for m in sorted(missing):
        print(f'  - {m}')

# エクスポート
bpy.ops.export_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/building_model_complete.glb', export_format='GLB')
print('\\nエクスポート完了: building_model_complete.glb')
"""

print(send_command_to_blender(code))
#!/usr/bin/env python3
"""
Pointエンティティ（247個）を3Dモデルに追加するスクリプト
"""
import socket
import json

def send_command_to_blender(code):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(180)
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

# 完成したGLBをインポート
bpy.ops.import_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/building_model_complete.glb')

# building_structure.jsonを読み込み
with open('/Users/takanoseiya/blender-mcp/building_structure.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 全entity_idを抽出
all_entity_ids = set(item['entity_id'] for item in data['items'])

# 現在のオブジェクト名
current_names = set(obj.name for obj in bpy.data.objects)

# 既に存在するentity_id
existing = all_entity_ids & current_names

# 不足しているentity_id
missing = all_entity_ids - current_names

print(f'全entity_id数: {len(all_entity_ids)}')
print(f'既存オブジェクト数: {len(current_names)}')
print(f'既に一致: {len(existing)}')
print(f'不足: {len(missing)}')

# 不足しているPointエンティティを小さな球体として作成
# 親エンティティの位置を基準に配置
parent_positions = {}
for item in data['items']:
    if item['component_type_id'] != 'Point':
        eid = item['entity_id']
        # 対応するオブジェクトがあれば位置を取得
        if eid in current_names:
            obj = bpy.data.objects.get(eid)
            if obj:
                parent_positions[item['point_id']] = obj.location.copy()

# Pointエンティティを作成
created = 0
for item in data['items']:
    if item['component_type_id'] == 'Point':
        eid = item['entity_id']
        if eid not in current_names:
            # 親の位置を取得
            parent_id = item.get('parent_id', '')
            pos = parent_positions.get(parent_id, (0, 0, 0))
            
            # 小さな球体を作成
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=pos)
            obj = bpy.context.active_object
            obj.name = eid
            created += 1

print(f'\\n作成したPointエンティティ: {created}個')

# 最終確認
final_names = set(obj.name for obj in bpy.data.objects)
final_matched = all_entity_ids & final_names
final_missing = all_entity_ids - final_names

print(f'\\n最終結果:')
print(f'  一致: {len(final_matched)}/{len(all_entity_ids)}')
print(f'  不足: {len(final_missing)}')

if final_missing:
    print('\\n不足しているentity_id:')
    for m in sorted(list(final_missing))[:20]:
        print(f'  - {m}')
    if len(final_missing) > 20:
        print(f'  ... 他{len(final_missing)-20}個')

# エクスポート
bpy.ops.export_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/building_model_all_entities.glb', export_format='GLB')
print('\\nエクスポート完了: building_model_all_entities.glb')
"""

print(send_command_to_blender(code))
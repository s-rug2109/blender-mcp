#!/usr/bin/env python3
"""GLBファイルのオブジェクト名を検証"""
import socket
import json

def send_command_to_blender(code):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(60)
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

# オブジェクト名を取得
obj_names = set(obj.name for obj in bpy.data.objects if obj.type == 'MESH')

# building_structure.jsonを読み込み
with open('/Users/takanoseiya/blender-mcp/building_structure.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 非Pointエンティティを抽出
entity_ids = set()
for item in data['items']:
    if item['component_type_id'] != 'Point':
        entity_ids.add(item['entity_id'])

# 一致確認
matched = obj_names & entity_ids
missing = entity_ids - obj_names

print(f'GLBオブジェクト数: {len(obj_names)}')
print(f'目標entity_id数: {len(entity_ids)}')
print(f'一致数: {len(matched)}')
print(f'不足数: {len(missing)}')
if missing:
    print('不足しているentity_id:')
    for m in sorted(missing):
        print(f'  - {m}')
else:
    print('全てのentity_idが網羅されています！')
"""

print(send_command_to_blender(code))
#!/usr/bin/env python3
"""
building_structure.jsonのentity_idとparent_idに基づいて
Blenderオブジェクトを作成し、親子関係を設定するスクリプト
"""
import socket
import json

def send_command_to_blender(command_type, params=None):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(300)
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

def create_building():
    code = r'''
import bpy
import json

# Load building structure data
with open('/Users/takanoseiya/blender-mcp/building_structure.json', 'r', encoding='utf-8') as f:
    building_data = json.load(f)

# シーンをクリア
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# マテリアル作成関数
def create_mat(name, color, metallic=0.0, roughness=0.5, emission=None, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (0, 0)
    principled.inputs['Base Color'].default_value = (*color, 1.0)
    principled.inputs['Metallic'].default_value = metallic
    principled.inputs['Roughness'].default_value = roughness
    if emission:
        principled.inputs['Emission Color'].default_value = (*emission, 1.0)
        principled.inputs['Emission Strength'].default_value = 5.0
    if alpha < 1.0:
        principled.inputs['Alpha'].default_value = alpha
        mat.blend_method = 'BLEND'
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

# マテリアル定義
mat_site = create_mat("Site", (0.1, 0.1, 0.12), roughness=0.8)
mat_building = create_mat("Building", (0.78, 0.80, 0.84), metallic=0.85, roughness=0.15)
mat_level = create_mat("Level", (0.9, 0.88, 0.85), roughness=0.5)
mat_room = create_mat("Room", (0.3, 0.3, 0.32), roughness=0.6)
mat_sensor = create_mat("Sensor", (0.1, 0.6, 0.2), metallic=0.4, roughness=0.3, emission=(0.0, 0.8, 0.2))
mat_lighting = create_mat("Lighting", (1.0, 0.97, 0.92), emission=(1.0, 0.97, 0.92))
mat_pac = create_mat("PAC", (0.95, 0.95, 0.95), metallic=0.3, roughness=0.4)
mat_point = create_mat("Point", (0.5, 0.5, 0.8), metallic=0.2, roughness=0.4)

# point_idからentity_idへのマッピングを作成
point_to_entity = {}
entity_to_item = {}
for item in building_data['items']:
    point_to_entity[item['point_id']] = item['entity_id']
    entity_to_item[item['entity_id']] = item

# 部屋の位置定義
room_positions = {
    'room_101': {'x': 1.5, 'y': 1.5, 'z': 0.3, 'w': 8, 'd': 7, 'h': 4.2},
    'room_102': {'x': 10.5, 'y': 1.5, 'z': 0.3, 'w': 11, 'd': 8, 'h': 4.2},
    'room_103': {'x': 22.5, 'y': 1.5, 'z': 0.3, 'w': 6, 'd': 6, 'h': 4.2},
    'room_104': {'x': 1.5, 'y': 10, 'z': 0.3, 'w': 7, 'd': 6, 'h': 4.2},
    'room_105': {'x': 9.5, 'y': 11, 'z': 0.3, 'w': 9, 'd': 6, 'h': 4.2},
    'room_106': {'x': 19.5, 'y': 11, 'z': 0.3, 'w': 9, 'd': 6, 'h': 4.2},
    'room_201': {'x': 1.5, 'y': 1.5, 'z': 4.5, 'w': 16, 'd': 12, 'h': 4.2},
    'room_202': {'x': 18.5, 'y': 1.5, 'z': 4.5, 'w': 8, 'd': 7, 'h': 4.2},
    'room_203': {'x': 18.5, 'y': 10, 'z': 4.5, 'w': 8, 'd': 7, 'h': 4.2},
    'room_204': {'x': 27.5, 'y': 1.5, 'z': 4.5, 'w': 3, 'd': 7, 'h': 4.2},
    'room_205': {'x': 27.5, 'y': 10, 'z': 4.5, 'w': 3, 'd': 7, 'h': 4.2},
    'room_301': {'x': 1.5, 'y': 1.5, 'z': 8.7, 'w': 14, 'd': 10, 'h': 4.2},
    'room_302': {'x': 16.5, 'y': 1.5, 'z': 8.7, 'w': 8, 'd': 7, 'h': 4.2},
    'room_303': {'x': 16.5, 'y': 10, 'z': 8.7, 'w': 8, 'd': 7, 'h': 4.2},
    'room_304': {'x': 25.5, 'y': 1.5, 'z': 8.7, 'w': 5, 'd': 15, 'h': 4.2},
}

# レベルの位置定義
level_positions = {
    'level_1F': {'z': 0.3},
    'level_2F': {'z': 4.5},
    'level_3F': {'z': 8.7},
}

# ビルのパラメータ
W, D, H = 32.0, 20.0, 4.2

print("=== building_structure.jsonからビル作成 ===")

# 作成したオブジェクトを保存
created_objects = {}

# エンティティをタイプ別に分類
sites = []
buildings = []
levels = []
rooms = []
sensors = []
lightings = []
pacs = []
points = []

for item in building_data['items']:
    comp_type = item['component_type_id']
    if comp_type == 'Site':
        sites.append(item)
    elif comp_type == 'Building':
        buildings.append(item)
    elif comp_type == 'Level':
        levels.append(item)
    elif comp_type == 'Space':
        rooms.append(item)
    elif 'EnvironmentalSensor' in comp_type:
        sensors.append(item)
    elif 'LightingFixture' in comp_type:
        lightings.append(item)
    elif 'PackageAirConditioner' in comp_type:
        pacs.append(item)
    elif comp_type == 'Point':
        points.append(item)

# 1. サイトを作成
print("1. サイト作成...")
for site in sites:
    bpy.ops.mesh.primitive_plane_add(size=80, location=(W/2, D/2, -0.02))
    obj = bpy.context.active_object
    obj.name = site['entity_id']
    obj.data.materials.append(mat_site)
    created_objects[site['entity_id']] = obj
    print(f"   作成: {site['entity_id']}")

# 2. ビルを作成
print("2. ビル作成...")
for building in buildings:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, 6.5))
    obj = bpy.context.active_object
    obj.name = building['entity_id']
    obj.scale = (W+0.4, D+0.4, 13)
    obj.data.materials.append(mat_building)
    created_objects[building['entity_id']] = obj
    print(f"   作成: {building['entity_id']}")

# 3. レベルを作成
print("3. レベル作成...")
for level in levels:
    entity_id = level['entity_id']
    if entity_id in level_positions:
        z = level_positions[entity_id]['z']
        bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, z+0.1))
        obj = bpy.context.active_object
        obj.name = entity_id
        obj.scale = (W, D, 0.2)
        obj.data.materials.append(mat_level)
        created_objects[entity_id] = obj
        print(f"   作成: {entity_id}")

# 4. 部屋を作成
print("4. 部屋作成...")
for room in rooms:
    entity_id = room['entity_id']
    if entity_id in room_positions:
        pos = room_positions[entity_id]
        x, y, z, w, d, h = pos['x'], pos['y'], pos['z'], pos['w'], pos['d'], pos['h']
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2, y+d/2, z+0.21))
        obj = bpy.context.active_object
        obj.name = entity_id
        obj.scale = (w, d, 0.02)
        obj.data.materials.append(mat_room)
        created_objects[entity_id] = obj
        print(f"   作成: {entity_id}")

# 5. センサーを作成
print("5. センサー作成...")
sensor_offset = {}
for sensor in sensors:
    entity_id = sensor['entity_id']
    parent_point_id = sensor['parent_id']
    parent_entity_id = point_to_entity.get(parent_point_id)
    
    if parent_entity_id and parent_entity_id in room_positions:
        pos = room_positions[parent_entity_id]
        x, y, z, w, d, h = pos['x'], pos['y'], pos['z'], pos['w'], pos['d'], pos['h']
        
        # 同じ部屋内のセンサーをオフセット
        if parent_entity_id not in sensor_offset:
            sensor_offset[parent_entity_id] = 0
        offset = sensor_offset[parent_entity_id] * 0.3
        sensor_offset[parent_entity_id] += 1
        
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(x+0.3+offset, y+0.3, z+h-0.3))
        obj = bpy.context.active_object
        obj.name = entity_id
        obj.data.materials.append(mat_sensor)
        created_objects[entity_id] = obj

print(f"   センサー作成数: {len([s for s in sensors if s['entity_id'] in created_objects])}")

# 6. 照明を作成
print("6. 照明作成...")
lighting_offset = {}
for lighting in lightings:
    entity_id = lighting['entity_id']
    parent_point_id = lighting['parent_id']
    parent_entity_id = point_to_entity.get(parent_point_id)
    
    if parent_entity_id and parent_entity_id in room_positions:
        pos = room_positions[parent_entity_id]
        x, y, z, w, d, h = pos['x'], pos['y'], pos['z'], pos['w'], pos['d'], pos['h']
        
        # 同じ部屋内の照明をオフセット
        if parent_entity_id not in lighting_offset:
            lighting_offset[parent_entity_id] = 0
        offset = lighting_offset[parent_entity_id] * 1.5
        lighting_offset[parent_entity_id] += 1
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2+offset%w, y+d/2, z+h-0.2))
        obj = bpy.context.active_object
        obj.name = entity_id
        obj.scale = (min(w*0.4, 1.2), min(d*0.4, 0.6), 0.05)
        obj.data.materials.append(mat_lighting)
        created_objects[entity_id] = obj

print(f"   照明作成数: {len([l for l in lightings if l['entity_id'] in created_objects])}")

# 7. エアコンを作成
print("7. エアコン作成...")
pac_offset = {}
for pac in pacs:
    entity_id = pac['entity_id']
    parent_point_id = pac['parent_id']
    parent_entity_id = point_to_entity.get(parent_point_id)
    
    if parent_entity_id and parent_entity_id in room_positions:
        pos = room_positions[parent_entity_id]
        x, y, z, w, d, h = pos['x'], pos['y'], pos['z'], pos['w'], pos['d'], pos['h']
        
        # 同じ部屋内のエアコンをオフセット
        if parent_entity_id not in pac_offset:
            pac_offset[parent_entity_id] = 0
        offset = pac_offset[parent_entity_id] * 2.0
        pac_offset[parent_entity_id] += 1
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w*0.9, y+0.2+offset%d, z+h-0.4))
        obj = bpy.context.active_object
        obj.name = entity_id
        obj.scale = (0.6, 0.3, 0.2)
        obj.data.materials.append(mat_pac)
        created_objects[entity_id] = obj

print(f"   エアコン作成数: {len([p for p in pacs if p['entity_id'] in created_objects])}")

# 8. 親子関係を設定
print("8. 親子関係設定...")
parent_count = 0
for item in building_data['items']:
    entity_id = item['entity_id']
    parent_point_id = item['parent_id']
    
    if parent_point_id == '$ROOT':
        continue
    
    parent_entity_id = point_to_entity.get(parent_point_id)
    
    if entity_id in created_objects and parent_entity_id in created_objects:
        child_obj = created_objects[entity_id]
        parent_obj = created_objects[parent_entity_id]
        child_obj.parent = parent_obj
        parent_count += 1

print(f"   親子関係設定数: {parent_count}")

# カメラとライトを追加
print("9. カメラ・ライト...")
bpy.ops.object.camera_add(location=(55, -40, 30))
cam = bpy.context.active_object
cam.name = "Camera"
cam.rotation_euler = (1.1, 0, 0.85)
bpy.context.scene.camera = cam

bpy.ops.object.light_add(type='SUN', location=(30, -20, 50))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 5
sun.rotation_euler = (0.7, 0.3, 0.4)

# レンダリング設定
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.samples = 256

print("\n=== 完了！ ===")
print(f"作成オブジェクト数: {len(created_objects)}")
print(f"マテリアル数: {len(bpy.data.materials)}")

# 作成されたentity_idの一覧を出力
print("\n作成されたentity_id:")
for eid in sorted(created_objects.keys()):
    print(f"  - {eid}")
'''
    return code

def main():
    print("building_structure.jsonからビルを作成中...")
    result = send_command_to_blender('execute_code', {'code': create_building()})
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
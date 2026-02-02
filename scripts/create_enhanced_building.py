#!/usr/bin/env python3
"""
AWS IoT TwinMakerのデータを基に、見栄えの良い建物モデルを作成するスクリプト
デジタルツインアプリケーション用に最適化
"""
import socket
import json
import os

def send_command_to_blender(command_type, params=None):
    """Blenderにコマンドを送信"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(120)
        sock.connect(('localhost', 9876))
        
        command = {
            'type': command_type,
            'params': params or {}
        }
        
        sock.sendall(json.dumps(command).encode('utf-8'))
        
        chunks = []
        while True:
            try:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
                try:
                    data = b''.join(chunks)
                    json.loads(data.decode('utf-8'))
                    break
                except json.JSONDecodeError:
                    continue
            except socket.timeout:
                break
        
        sock.close()
        response = b''.join(chunks)
        return json.loads(response.decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

def save_basic_model_as_gltf():
    """現在の基本モデルをglTF形式で保存"""
    code = '''
import bpy
import os

output_path = os.path.join(os.getcwd(), "building_model_basic.glb")

bpy.ops.export_scene.gltf(
    filepath=output_path,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_materials='EXPORT'
)

print(f"基本モデルを保存しました: {output_path}")
'''
    return code

def save_enhanced_model_as_gltf():
    """拡張モデルをglTF形式で保存"""
    code = '''
import bpy
import os

output_path = os.path.join(os.getcwd(), "building_model_enhanced.glb")

bpy.ops.export_scene.gltf(
    filepath=output_path,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_materials='EXPORT'
)

print(f"拡張モデルを保存しました: {output_path}")
'''
    return code

def create_enhanced_building_code():
    """見栄えの良い建物モデルを作成するコード"""
    
    code = r'''
import bpy
import math

# 既存のオブジェクトを全て削除
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# コレクションを作成
def create_collection(name, parent=None):
    collection = bpy.data.collections.new(name)
    if parent:
        parent.children.link(collection)
    else:
        bpy.context.scene.collection.children.link(collection)
    return collection

# マテリアルを作成（PBR対応）
def create_pbr_material(name, base_color, metallic=0.0, roughness=0.5, emission=None, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (0, 0)
    principled.inputs['Base Color'].default_value = (*base_color, 1.0)
    principled.inputs['Metallic'].default_value = metallic
    principled.inputs['Roughness'].default_value = roughness
    
    if emission:
        principled.inputs['Emission Color'].default_value = (*emission, 1.0)
        principled.inputs['Emission Strength'].default_value = 1.0
    
    if alpha < 1.0:
        principled.inputs['Alpha'].default_value = alpha
        mat.blend_method = 'BLEND'
    
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

# ガラスマテリアル
def create_glass_material(name, tint=(0.8, 0.9, 1.0)):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (0, 0)
    principled.inputs['Base Color'].default_value = (*tint, 1.0)
    principled.inputs['Metallic'].default_value = 0.0
    principled.inputs['Roughness'].default_value = 0.1
    principled.inputs['Alpha'].default_value = 0.3
    principled.inputs['IOR'].default_value = 1.45
    
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    
    mat.blend_method = 'BLEND'
    return mat

# コレクション作成
building_collection = create_collection("Building_A")
floors_collection = create_collection("Floors", building_collection)
equipment_collection = create_collection("Equipment", building_collection)

# 建物パラメータ
BUILDING_WIDTH = 25.0
BUILDING_DEPTH = 15.0
FLOOR_HEIGHT = 3.5
NUM_FLOORS = 3
WALL_THICKNESS = 0.3

# マテリアル作成
mat_concrete = create_pbr_material("Concrete", (0.6, 0.6, 0.6), metallic=0.0, roughness=0.8)
mat_floor_1f = create_pbr_material("Floor_1F", (0.3, 0.35, 0.4), metallic=0.1, roughness=0.6)
mat_floor_2f = create_pbr_material("Floor_2F", (0.35, 0.4, 0.35), metallic=0.1, roughness=0.6)
mat_floor_3f = create_pbr_material("Floor_3F", (0.4, 0.35, 0.35), metallic=0.1, roughness=0.6)
mat_ceiling = create_pbr_material("Ceiling", (0.95, 0.95, 0.95), metallic=0.0, roughness=0.3)
mat_glass = create_glass_material("Glass", (0.7, 0.85, 1.0))
mat_frame = create_pbr_material("Window_Frame", (0.2, 0.2, 0.2), metallic=0.8, roughness=0.3)

# 部屋タイプ別マテリアル
room_materials = {
    '会議室': create_pbr_material("Room_Meeting", (0.2, 0.35, 0.5), roughness=0.4),
    '大会議室': create_pbr_material("Room_LargeMeeting", (0.15, 0.3, 0.55), roughness=0.4),
    '事務室': create_pbr_material("Room_Office", (0.45, 0.45, 0.45), roughness=0.5),
    '受付': create_pbr_material("Room_Reception", (0.6, 0.5, 0.3), roughness=0.4),
    '倉庫': create_pbr_material("Room_Storage", (0.4, 0.35, 0.3), roughness=0.7),
    'サーバー室': create_pbr_material("Room_Server", (0.15, 0.15, 0.2), roughness=0.3, emission=(0.0, 0.3, 0.5)),
    '休憩室': create_pbr_material("Room_Break", (0.5, 0.4, 0.35), roughness=0.5),
    '応接室': create_pbr_material("Room_Guest", (0.45, 0.35, 0.45), roughness=0.4),
    '資料室': create_pbr_material("Room_Archive", (0.4, 0.4, 0.35), roughness=0.6),
    '役員室': create_pbr_material("Room_Executive", (0.5, 0.4, 0.25), metallic=0.2, roughness=0.3),
    '秘書室': create_pbr_material("Room_Secretary", (0.5, 0.4, 0.4), roughness=0.4),
    'ラウンジ': create_pbr_material("Room_Lounge", (0.3, 0.5, 0.45), roughness=0.4),
}

# 設備機器マテリアル
mat_sensor = create_pbr_material("Sensor", (0.1, 0.7, 0.2), metallic=0.3, roughness=0.4, emission=(0.0, 0.5, 0.1))
mat_lighting = create_pbr_material("Lighting", (1.0, 0.95, 0.8), metallic=0.5, roughness=0.2, emission=(1.0, 0.95, 0.8))
mat_pac = create_pbr_material("PAC", (0.9, 0.9, 0.9), metallic=0.6, roughness=0.3)

# 部屋レイアウト
room_layouts = {
    'level_1F': {
        'room_101': {'x': 0.5, 'y': 0.5, 'width': 6, 'depth': 5, 'name': '会議室101'},
        'room_102': {'x': 7, 'y': 0.5, 'width': 9, 'depth': 6, 'name': '事務室102'},
        'room_103': {'x': 16.5, 'y': 0.5, 'width': 4, 'depth': 4, 'name': '受付103'},
        'room_104': {'x': 0.5, 'y': 6, 'width': 5, 'depth': 4, 'name': '倉庫104'},
        'room_105': {'x': 6, 'y': 7, 'width': 7, 'depth': 5, 'name': 'サーバー室105'},
        'room_106': {'x': 13.5, 'y': 7, 'width': 7, 'depth': 5, 'name': '休憩室106'},
    },
    'level_2F': {
        'room_201': {'x': 0.5, 'y': 0.5, 'width': 12, 'depth': 9, 'name': '大会議室201'},
        'room_202': {'x': 13, 'y': 0.5, 'width': 6, 'depth': 5, 'name': '事務室202'},
        'room_203': {'x': 13, 'y': 6, 'width': 6, 'depth': 5, 'name': '事務室203'},
        'room_204': {'x': 19.5, 'y': 0.5, 'width': 4, 'depth': 5, 'name': '応接室204'},
        'room_205': {'x': 19.5, 'y': 6, 'width': 4, 'depth': 5, 'name': '資料室205'},
    },
    'level_3F': {
        'room_301': {'x': 0.5, 'y': 0.5, 'width': 10, 'depth': 7, 'name': '役員室301'},
        'room_302': {'x': 11, 'y': 0.5, 'width': 6, 'depth': 5, 'name': '秘書室302'},
        'room_303': {'x': 11, 'y': 6, 'width': 6, 'depth': 5, 'name': '会議室303'},
        'room_304': {'x': 17.5, 'y': 0.5, 'width': 6, 'depth': 11, 'name': 'ラウンジ304'},
    }
}

# 建物の基礎を作成
print("建物の基礎を作成中...")
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, -0.25))
foundation = bpy.context.active_object
foundation.name = "Foundation"
foundation.scale = (BUILDING_WIDTH + 2, BUILDING_DEPTH + 2, 0.5)
foundation.data.materials.append(mat_concrete)

# 各フロアを作成
print("各フロアを作成中...")
for floor_idx, (floor_id, rooms) in enumerate(room_layouts.items()):
    floor_num = floor_id.replace('level_', '')
    z_offset = floor_idx * FLOOR_HEIGHT + 0.1
    
    print(f"  {floor_num}を作成中...")
    
    # フロアスラブ
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_offset))
    slab = bpy.context.active_object
    slab.name = f"Floor_{floor_num}_Slab"
    slab.scale = (BUILDING_WIDTH, BUILDING_DEPTH, 0.2)
    floor_mats = {'1F': mat_floor_1f, '2F': mat_floor_2f, '3F': mat_floor_3f}
    slab.data.materials.append(floor_mats.get(floor_num, mat_concrete))
    
    # 天井
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_offset + FLOOR_HEIGHT - 0.1))
    ceiling = bpy.context.active_object
    ceiling.name = f"Floor_{floor_num}_Ceiling"
    ceiling.scale = (BUILDING_WIDTH - 0.2, BUILDING_DEPTH - 0.2, 0.05)
    ceiling.data.materials.append(mat_ceiling)
    
    # 外壁（窓付き）
    for i in range(5):
        window_x = 2 + i * 4.5
        
        # 窓ガラス
        bpy.ops.mesh.primitive_cube_add(size=1, location=(window_x, -0.05, z_offset + 1.9))
        glass = bpy.context.active_object
        glass.name = f"Window_S_{floor_num}_{i}"
        glass.scale = (3.2, 0.05, 2.0)
        glass.data.materials.append(mat_glass)
        
        # 窓枠
        bpy.ops.mesh.primitive_cube_add(size=1, location=(window_x, -0.1, z_offset + 1.9))
        frame = bpy.context.active_object
        frame.name = f"Frame_S_{floor_num}_{i}"
        frame.scale = (3.4, 0.08, 2.1)
        frame.data.materials.append(mat_frame)
    
    # 後面壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH, z_offset + FLOOR_HEIGHT/2))
    wall_n = bpy.context.active_object
    wall_n.name = f"Wall_N_{floor_num}"
    wall_n.scale = (BUILDING_WIDTH, WALL_THICKNESS, FLOOR_HEIGHT)
    wall_n.data.materials.append(mat_concrete)
    
    # 左側壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, BUILDING_DEPTH/2, z_offset + FLOOR_HEIGHT/2))
    wall_w = bpy.context.active_object
    wall_w.name = f"Wall_W_{floor_num}"
    wall_w.scale = (WALL_THICKNESS, BUILDING_DEPTH, FLOOR_HEIGHT)
    wall_w.data.materials.append(mat_concrete)
    
    # 右側壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH, BUILDING_DEPTH/2, z_offset + FLOOR_HEIGHT/2))
    wall_e = bpy.context.active_object
    wall_e.name = f"Wall_E_{floor_num}"
    wall_e.scale = (WALL_THICKNESS, BUILDING_DEPTH, FLOOR_HEIGHT)
    wall_e.data.materials.append(mat_concrete)
    
    # 各部屋
    for room_id, room_data in rooms.items():
        x = room_data['x']
        y = room_data['y']
        width = room_data['width']
        depth = room_data['depth']
        name = room_data['name']
        
        # 部屋の床
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width/2, y + depth/2, z_offset + 0.12))
        room_floor = bpy.context.active_object
        room_floor.name = f"{room_id}_floor"
        room_floor.scale = (width - 0.05, depth - 0.05, 0.02)
        
        room_mat = mat_floor_1f
        for room_type, mat in room_materials.items():
            if room_type in name:
                room_mat = mat
                break
        room_floor.data.materials.append(room_mat)
        
        # 内壁
        wall_height = FLOOR_HEIGHT - 0.5
        wall_mat = create_pbr_material(f"{room_id}_wall_mat", (0.92, 0.92, 0.9), roughness=0.6)
        
        for wall_name, loc, scale in [
            ("front", (x + width/2, y, z_offset + wall_height/2 + 0.1), (width, 0.1, wall_height)),
            ("back", (x + width/2, y + depth, z_offset + wall_height/2 + 0.1), (width, 0.1, wall_height)),
            ("left", (x, y + depth/2, z_offset + wall_height/2 + 0.1), (0.1, depth, wall_height)),
            ("right", (x + width, y + depth/2, z_offset + wall_height/2 + 0.1), (0.1, depth, wall_height)),
        ]:
            bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
            wall = bpy.context.active_object
            wall.name = f"{room_id}_wall_{wall_name}"
            wall.scale = scale
            wall.data.materials.append(wall_mat)
        
        # ドア
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width/2, y - 0.05, z_offset + 1.1))
        door = bpy.context.active_object
        door.name = f"{room_id}_door"
        door.scale = (0.9, 0.05, 2.1)
        door.data.materials.append(create_pbr_material(f"{room_id}_door_mat", (0.4, 0.3, 0.2), roughness=0.4))
        
        # 設備機器
        room_center_x = x + width / 2
        room_center_y = y + depth / 2
        
        # 照明
        bpy.ops.mesh.primitive_cube_add(size=1, location=(room_center_x, room_center_y, z_offset + FLOOR_HEIGHT - 0.15))
        light = bpy.context.active_object
        light.name = f"{room_id}_light"
        light.scale = (0.6, 0.3, 0.05)
        light.data.materials.append(mat_lighting)
        
        # センサー
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(x + 0.3, y + 0.3, z_offset + 2.5))
        sensor = bpy.context.active_object
        sensor.name = f"{room_id}_sensor"
        sensor.data.materials.append(mat_sensor)
        
        # エアコン
        bpy.ops.mesh.primitive_cube_add(size=1, location=(room_center_x, y + 0.2, z_offset + 2.8))
        pac = bpy.context.active_object
        pac.name = f"{room_id}_pac"
        pac.scale = (1.0, 0.25, 0.35)
        pac.data.materials.append(mat_pac)

# 屋上
print("屋上を作成中...")
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, NUM_FLOORS * FLOOR_HEIGHT + 0.2))
roof = bpy.context.active_object
roof.name = "Roof"
roof.scale = (BUILDING_WIDTH + 0.5, BUILDING_DEPTH + 0.5, 0.3)
roof.data.materials.append(mat_concrete)

# カメラ
print("カメラを設定中...")
bpy.ops.object.camera_add(location=(40, -25, 20))
camera = bpy.context.active_object
camera.name = "Main_Camera"
camera.rotation_euler = (1.2, 0, 0.9)
bpy.context.scene.camera = camera

# ライティング
print("ライティングを設定中...")
bpy.ops.object.light_add(type='SUN', location=(20, -10, 30))
sun = bpy.context.active_object
sun.name = "Sun_Light"
sun.data.energy = 3
sun.rotation_euler = (0.8, 0.2, 0.5)

bpy.ops.object.light_add(type='AREA', location=(12.5, 7.5, 15))
area = bpy.context.active_object
area.name = "Area_Light"
area.data.energy = 500
area.data.size = 20

# ワールド設定
world = bpy.data.worlds.new("Building_World")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.8, 0.85, 0.95, 1.0)
bg.inputs['Strength'].default_value = 0.5

print("\n建物モデルの作成が完了しました！")
print(f"フロア数: {NUM_FLOORS}")
print(f"部屋数: {sum(len(rooms) for rooms in room_layouts.values())}")
'''
    return code

def main():
    print("=" * 60)
    print("デジタルツイン用建物モデル作成")
    print("=" * 60)
    
    # まず現在の基本モデルをglTF形式で保存
    print("\n1. 基本モデルをglTF形式で保存中...")
    result = send_command_to_blender('execute_code', {'code': save_basic_model_as_gltf()})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 拡張モデルを作成
    print("\n2. 拡張建物モデルを作成中...")
    result = send_command_to_blender('execute_code', {'code': create_enhanced_building_code()})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 拡張モデルをglTF形式で保存
    print("\n3. 拡張モデルをglTF形式で保存中...")
    result = send_command_to_blender('execute_code', {'code': save_enhanced_model_as_gltf()})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # シーン情報を取得
    print("\n4. シーン情報:")
    scene_result = send_command_to_blender('get_scene_info')
    print(json.dumps(scene_result, indent=2, ensure_ascii=False))
    
    print("\n" + "=" * 60)
    print("完了！")
    print("=" * 60)
    print("\n生成されたファイル:")
    print("  - building_model_basic.glb (基本モデル)")
    print("  - building_model_enhanced.glb (拡張モデル)")

if __name__ == '__main__':
    main()

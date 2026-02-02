#!/usr/bin/env python3
"""
AWS IoT TwinMakerのデータを基にBlenderで建物モデルを作成するスクリプト
"""
import socket
import json
import os

def send_command_to_blender(command_type, params=None):
    """Blenderにコマンドを送信"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(60)
        sock.connect(('localhost', 9876))
        
        command = {
            'type': command_type,
            'params': params or {}
        }
        
        sock.sendall(json.dumps(command).encode('utf-8'))
        response = sock.recv(65536)
        sock.close()
        
        return json.loads(response.decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

def load_building_structure():
    """建物構造データを読み込む"""
    with open('building_structure.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def create_building_blender_code(structure):
    """Blenderで建物を作成するPythonコード"""
    
    # 部屋のレイアウト定義（フロアごと）
    room_layouts = {
        'level_1F': {
            'room_101': {'x': 0, 'y': 0, 'width': 6, 'depth': 5, 'name': '会議室101'},
            'room_102': {'x': 7, 'y': 0, 'width': 8, 'depth': 5, 'name': '事務室102'},
            'room_103': {'x': 16, 'y': 0, 'width': 4, 'depth': 5, 'name': '受付103'},
            'room_104': {'x': 0, 'y': 6, 'width': 5, 'depth': 4, 'name': '倉庫104'},
            'room_105': {'x': 6, 'y': 6, 'width': 6, 'depth': 4, 'name': 'サーバー室105'},
            'room_106': {'x': 13, 'y': 6, 'width': 7, 'depth': 4, 'name': '休憩室106'},
        },
        'level_2F': {
            'room_201': {'x': 0, 'y': 0, 'width': 10, 'depth': 8, 'name': '大会議室201'},
            'room_202': {'x': 11, 'y': 0, 'width': 5, 'depth': 5, 'name': '事務室202'},
            'room_203': {'x': 11, 'y': 6, 'width': 5, 'depth': 4, 'name': '事務室203'},
            'room_204': {'x': 17, 'y': 0, 'width': 3, 'depth': 5, 'name': '応接室204'},
            'room_205': {'x': 17, 'y': 6, 'width': 3, 'depth': 4, 'name': '資料室205'},
        },
        'level_3F': {
            'room_301': {'x': 0, 'y': 0, 'width': 8, 'depth': 6, 'name': '役員室301'},
            'room_302': {'x': 9, 'y': 0, 'width': 5, 'depth': 4, 'name': '秘書室302'},
            'room_303': {'x': 9, 'y': 5, 'width': 5, 'depth': 5, 'name': '会議室303'},
            'room_304': {'x': 15, 'y': 0, 'width': 5, 'depth': 10, 'name': 'ラウンジ304'},
        }
    }
    
    code = '''
import bpy
import math

# 既存のオブジェクトを削除（カメラとライト以外）
for obj in list(bpy.data.objects):
    if obj.type not in ['CAMERA', 'LIGHT']:
        bpy.data.objects.remove(obj, do_unlink=True)

# マテリアルを作成
def create_material(name, color, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    principled = nodes.get("Principled BSDF")
    if principled:
        principled.inputs["Base Color"].default_value = (*color, 1.0)
        principled.inputs["Roughness"].default_value = 0.5
        if alpha < 1.0:
            principled.inputs["Alpha"].default_value = alpha
            mat.blend_method = 'BLEND'
    return mat

# マテリアル定義
floor_colors = {
    '1F': (0.7, 0.7, 0.8),  # 薄い青
    '2F': (0.7, 0.8, 0.7),  # 薄い緑
    '3F': (0.8, 0.7, 0.7),  # 薄い赤
}

room_type_colors = {
    '会議室': (0.3, 0.5, 0.8),
    '大会議室': (0.2, 0.4, 0.9),
    '事務室': (0.6, 0.6, 0.6),
    '受付': (0.9, 0.7, 0.3),
    '倉庫': (0.5, 0.4, 0.3),
    'サーバー室': (0.2, 0.2, 0.3),
    '休憩室': (0.8, 0.6, 0.4),
    '応接室': (0.6, 0.4, 0.6),
    '資料室': (0.5, 0.5, 0.4),
    '役員室': (0.8, 0.6, 0.2),
    '秘書室': (0.7, 0.5, 0.5),
    'ラウンジ': (0.4, 0.7, 0.6),
}

equipment_colors = {
    'sensor': (0.0, 0.8, 0.2),
    'lighting': (1.0, 0.9, 0.0),
    'pac': (0.0, 0.5, 1.0),
    'card_reader': (0.8, 0.0, 0.0),
    'door_sensor': (0.6, 0.3, 0.0),
}

# 建物の基礎を作成
building_width = 20
building_depth = 10
floor_height = 3.0

# 建物の外壁を作成
def create_floor_base(floor_num, z_offset):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(building_width/2, building_depth/2, z_offset + 0.05))
    base = bpy.context.active_object
    base.name = f"Floor_{floor_num}_Base"
    base.scale = (building_width, building_depth, 0.1)
    
    mat = create_material(f"Floor_{floor_num}_Mat", floor_colors.get(floor_num, (0.5, 0.5, 0.5)))
    base.data.materials.append(mat)
    return base

# 部屋を作成
def create_room(room_id, room_data, floor_num, z_offset):
    x = room_data['x']
    y = room_data['y']
    width = room_data['width']
    depth = room_data['depth']
    name = room_data['name']
    
    # 部屋の床
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width/2, y + depth/2, z_offset + 0.15))
    room_floor = bpy.context.active_object
    room_floor.name = f"{room_id}_floor"
    room_floor.scale = (width - 0.1, depth - 0.1, 0.1)
    
    # 部屋タイプに基づいて色を決定
    room_color = (0.5, 0.5, 0.5)
    for room_type, color in room_type_colors.items():
        if room_type in name:
            room_color = color
            break
    
    mat = create_material(f"{room_id}_mat", room_color)
    room_floor.data.materials.append(mat)
    
    # 壁を作成（4面）
    wall_height = floor_height - 0.3
    wall_thickness = 0.1
    
    # 前壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width/2, y, z_offset + wall_height/2 + 0.2))
    front_wall = bpy.context.active_object
    front_wall.name = f"{room_id}_wall_front"
    front_wall.scale = (width, wall_thickness, wall_height)
    
    # 後壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width/2, y + depth, z_offset + wall_height/2 + 0.2))
    back_wall = bpy.context.active_object
    back_wall.name = f"{room_id}_wall_back"
    back_wall.scale = (width, wall_thickness, wall_height)
    
    # 左壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + depth/2, z_offset + wall_height/2 + 0.2))
    left_wall = bpy.context.active_object
    left_wall.name = f"{room_id}_wall_left"
    left_wall.scale = (wall_thickness, depth, wall_height)
    
    # 右壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + width, y + depth/2, z_offset + wall_height/2 + 0.2))
    right_wall = bpy.context.active_object
    right_wall.name = f"{room_id}_wall_right"
    right_wall.scale = (wall_thickness, depth, wall_height)
    
    # 壁のマテリアル
    wall_mat = create_material(f"{room_id}_wall_mat", (0.9, 0.9, 0.9), alpha=0.3)
    for wall in [front_wall, back_wall, left_wall, right_wall]:
        wall.data.materials.append(wall_mat)
    
    # 部屋名のテキストを追加
    bpy.ops.object.text_add(location=(x + width/2, y + depth/2, z_offset + 0.3))
    text_obj = bpy.context.active_object
    text_obj.name = f"{room_id}_label"
    text_obj.data.body = name
    text_obj.data.size = 0.5
    text_obj.data.align_x = 'CENTER'
    text_obj.data.align_y = 'CENTER'
    text_obj.rotation_euler = (math.pi/2, 0, 0)
    
    return room_floor

# 設備機器を作成
def create_equipment(eq_type, eq_id, room_x, room_y, room_width, room_depth, z_offset, index):
    # 部屋内のランダムな位置に配置
    offset_x = (index % 3) * 1.5 + 0.5
    offset_y = (index // 3) * 1.5 + 0.5
    
    x = room_x + min(offset_x, room_width - 0.5)
    y = room_y + min(offset_y, room_depth - 0.5)
    z = z_offset + 2.5  # 天井近く
    
    if eq_type == 'sensor':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x, y, z))
    elif eq_type == 'lighting':
        bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.1, location=(x, y, z))
    elif eq_type == 'pac':
        bpy.ops.mesh.primitive_cube_add(size=0.5, location=(x, y, z - 0.5))
    elif eq_type == 'card_reader':
        bpy.ops.mesh.primitive_cube_add(size=0.2, location=(room_x + 0.2, room_y + 0.1, z_offset + 1.2))
    elif eq_type == 'door_sensor':
        bpy.ops.mesh.primitive_cube_add(size=0.15, location=(room_x + 0.1, room_y, z_offset + 2.0))
    
    eq_obj = bpy.context.active_object
    eq_obj.name = eq_id
    
    mat = create_material(f"{eq_id}_mat", equipment_colors.get(eq_type, (0.5, 0.5, 0.5)))
    eq_obj.data.materials.append(mat)
    
    return eq_obj

# 部屋レイアウト
room_layouts = ''' + json.dumps(room_layouts, ensure_ascii=False) + '''

# フロアと部屋を作成
for floor_idx, (floor_id, rooms) in enumerate(room_layouts.items()):
    floor_num = floor_id.replace('level_', '')
    z_offset = floor_idx * floor_height
    
    # フロアベースを作成
    create_floor_base(floor_num, z_offset)
    
    # 各部屋を作成
    for room_id, room_data in rooms.items():
        create_room(room_id, room_data, floor_num, z_offset)

# カメラを調整
camera = bpy.data.objects.get("Camera")
if camera:
    camera.location = (35, -20, 25)
    camera.rotation_euler = (1.0, 0, 0.9)

# ライトを調整
light = bpy.data.objects.get("Light")
if light:
    light.location = (10, 5, 15)
    light.data.energy = 2000
    light.data.type = 'SUN'

# 追加のライト
bpy.ops.object.light_add(type='POINT', location=(10, 5, 8))
point_light = bpy.context.active_object
point_light.name = "Building_Light"
point_light.data.energy = 1000

print("建物モデルが作成されました！")
print(f"フロア数: 3")
print(f"部屋数: {sum(len(rooms) for rooms in room_layouts.values())}")
'''
    
    return code

def add_equipment_to_model(structure):
    """設備機器を追加するコード"""
    
    # 部屋のレイアウト定義
    room_layouts = {
        'level_1F': {
            'room_101': {'x': 0, 'y': 0, 'width': 6, 'depth': 5},
            'room_102': {'x': 7, 'y': 0, 'width': 8, 'depth': 5},
            'room_103': {'x': 16, 'y': 0, 'width': 4, 'depth': 5},
            'room_104': {'x': 0, 'y': 6, 'width': 5, 'depth': 4},
            'room_105': {'x': 6, 'y': 6, 'width': 6, 'depth': 4},
            'room_106': {'x': 13, 'y': 6, 'width': 7, 'depth': 4},
        },
        'level_2F': {
            'room_201': {'x': 0, 'y': 0, 'width': 10, 'depth': 8},
            'room_202': {'x': 11, 'y': 0, 'width': 5, 'depth': 5},
            'room_203': {'x': 11, 'y': 6, 'width': 5, 'depth': 4},
            'room_204': {'x': 17, 'y': 0, 'width': 3, 'depth': 5},
            'room_205': {'x': 17, 'y': 6, 'width': 3, 'depth': 4},
        },
        'level_3F': {
            'room_301': {'x': 0, 'y': 0, 'width': 8, 'depth': 6},
            'room_302': {'x': 9, 'y': 0, 'width': 5, 'depth': 4},
            'room_303': {'x': 9, 'y': 5, 'width': 5, 'depth': 5},
            'room_304': {'x': 15, 'y': 0, 'width': 5, 'depth': 10},
        }
    }
    
    floor_height = 3.0
    floor_z = {'level_1F': 0, 'level_2F': 3.0, 'level_3F': 6.0}
    
    equipment_code = '''
import bpy

# 設備機器の色
equipment_colors = {
    'sensor': (0.0, 0.8, 0.2),
    'lighting': (1.0, 0.9, 0.0),
    'pac': (0.0, 0.5, 1.0),
    'card_reader': (0.8, 0.0, 0.0),
    'door_sensor': (0.6, 0.3, 0.0),
}

def create_material(name, color):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    principled = nodes.get("Principled BSDF")
    if principled:
        principled.inputs["Base Color"].default_value = (*color, 1.0)
        principled.inputs["Emission Color"].default_value = (*color, 1.0)
        principled.inputs["Emission Strength"].default_value = 0.5
    return mat

'''
    
    # 各設備タイプごとに処理
    for eq_type, eq_list in structure['equipment'].items():
        for idx, eq in enumerate(eq_list):
            parent_room = eq['parent']
            
            # 親の部屋を探す
            room_layout = None
            floor_id = None
            for fid, rooms in room_layouts.items():
                if parent_room in rooms:
                    room_layout = rooms[parent_room]
                    floor_id = fid
                    break
            
            if room_layout and floor_id:
                z_offset = floor_z[floor_id]
                
                # 部屋内の位置を計算
                offset_x = (idx % 3) * 1.2 + 0.5
                offset_y = (idx // 3) * 1.2 + 0.5
                
                x = room_layout['x'] + min(offset_x, room_layout['width'] - 0.5)
                y = room_layout['y'] + min(offset_y, room_layout['depth'] - 0.5)
                
                if eq_type == 'sensors':
                    z = z_offset + 2.5
                    equipment_code += f'''
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=({x}, {y}, {z}))
obj = bpy.context.active_object
obj.name = "{eq['id']}"
mat = create_material("{eq['id']}_mat", equipment_colors['sensor'])
obj.data.materials.append(mat)
'''
                elif eq_type == 'lighting':
                    z = z_offset + 2.8
                    equipment_code += f'''
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.08, location=({x}, {y}, {z}))
obj = bpy.context.active_object
obj.name = "{eq['id']}"
mat = create_material("{eq['id']}_mat", equipment_colors['lighting'])
obj.data.materials.append(mat)
'''
                elif eq_type == 'pac':
                    z = z_offset + 2.2
                    equipment_code += f'''
bpy.ops.mesh.primitive_cube_add(size=1, location=({x}, {y}, {z}))
obj = bpy.context.active_object
obj.name = "{eq['id']}"
obj.scale = (0.8, 0.25, 0.3)
mat = create_material("{eq['id']}_mat", equipment_colors['pac'])
obj.data.materials.append(mat)
'''
    
    equipment_code += '''
print("設備機器が追加されました！")
'''
    
    return equipment_code

def main():
    print("建物モデルを作成中...")
    
    # 建物構造を読み込む
    structure = load_building_structure()
    
    # 建物作成コードを生成
    building_code = create_building_blender_code(structure)
    
    # Blenderで建物を作成
    print("Blenderで建物を作成中...")
    result = send_command_to_blender('execute_code', {'code': building_code})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    if result.get('status') == 'success':
        print("\n設備機器を追加中...")
        equipment_code = add_equipment_to_model(structure)
        result2 = send_command_to_blender('execute_code', {'code': equipment_code})
        print(json.dumps(result2, indent=2, ensure_ascii=False))
    
    # シーン情報を取得
    print("\n更新されたシーン情報:")
    scene_result = send_command_to_blender('get_scene_info')
    print(json.dumps(scene_result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()

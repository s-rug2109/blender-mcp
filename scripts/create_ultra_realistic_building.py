#!/usr/bin/env python3
"""
超リアルな建物モデルを作成するスクリプト
"""
import socket
import json

def send_command_to_blender(command_type, params=None):
    """Blenderにコマンドを送信"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(180)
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

def create_ultra_realistic_building():
    """超リアルな建物モデルを作成"""
    
    code = r'''
import bpy
import math
import random

# 既存のオブジェクトを全て削除
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# マテリアル作成関数
def create_material(name, color, metallic=0.0, roughness=0.5, emission=None, alpha=1.0):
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
        principled.inputs['Emission Strength'].default_value = 2.0
    
    if alpha < 1.0:
        principled.inputs['Alpha'].default_value = alpha
        mat.blend_method = 'BLEND'
    
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

# 建物パラメータ
BUILDING_WIDTH = 30.0
BUILDING_DEPTH = 18.0
FLOOR_HEIGHT = 4.0
NUM_FLOORS = 3

# マテリアル作成
mat_concrete_dark = create_material("Concrete_Dark", (0.35, 0.35, 0.38), roughness=0.9)
mat_concrete_light = create_material("Concrete_Light", (0.7, 0.7, 0.72), roughness=0.8)
mat_glass_blue = create_material("Glass_Blue", (0.6, 0.75, 0.9), metallic=0.1, roughness=0.05, alpha=0.25)
mat_glass_tinted = create_material("Glass_Tinted", (0.3, 0.4, 0.5), metallic=0.1, roughness=0.05, alpha=0.4)
mat_metal_frame = create_material("Metal_Frame", (0.15, 0.15, 0.18), metallic=0.95, roughness=0.2)
mat_metal_silver = create_material("Metal_Silver", (0.8, 0.8, 0.82), metallic=0.9, roughness=0.3)
mat_wood_floor = create_material("Wood_Floor", (0.45, 0.32, 0.2), roughness=0.6)
mat_carpet_blue = create_material("Carpet_Blue", (0.15, 0.2, 0.35), roughness=0.95)
mat_carpet_gray = create_material("Carpet_Gray", (0.4, 0.4, 0.42), roughness=0.95)
mat_wall_white = create_material("Wall_White", (0.95, 0.95, 0.93), roughness=0.7)
mat_ceiling_tile = create_material("Ceiling_Tile", (0.92, 0.92, 0.9), roughness=0.6)
mat_door_wood = create_material("Door_Wood", (0.35, 0.22, 0.12), roughness=0.5)
mat_door_glass = create_material("Door_Glass", (0.7, 0.8, 0.85), metallic=0.05, roughness=0.1, alpha=0.3)
mat_handrail = create_material("Handrail", (0.6, 0.6, 0.62), metallic=0.85, roughness=0.25)

# 設備マテリアル
mat_led_panel = create_material("LED_Panel", (1.0, 0.98, 0.95), emission=(1.0, 0.98, 0.95))
mat_sensor_green = create_material("Sensor_Green", (0.1, 0.6, 0.2), metallic=0.4, roughness=0.3, emission=(0.0, 0.8, 0.2))
mat_sensor_red = create_material("Sensor_Red", (0.7, 0.1, 0.1), metallic=0.4, roughness=0.3, emission=(1.0, 0.0, 0.0))
mat_ac_unit = create_material("AC_Unit", (0.95, 0.95, 0.95), metallic=0.3, roughness=0.4)
mat_ac_vent = create_material("AC_Vent", (0.2, 0.2, 0.22), metallic=0.6, roughness=0.3)
mat_sprinkler = create_material("Sprinkler", (0.75, 0.0, 0.0), metallic=0.7, roughness=0.3)
mat_smoke_detector = create_material("Smoke_Detector", (0.9, 0.9, 0.88), roughness=0.5)
mat_exit_sign = create_material("Exit_Sign", (0.0, 0.8, 0.0), emission=(0.0, 1.0, 0.0))
mat_cable_tray = create_material("Cable_Tray", (0.3, 0.3, 0.32), metallic=0.7, roughness=0.4)

# 部屋タイプ別マテリアル
room_floor_materials = {
    '会議室': mat_carpet_blue,
    '大会議室': mat_carpet_blue,
    '事務室': mat_carpet_gray,
    '受付': mat_wood_floor,
    '倉庫': mat_concrete_light,
    'サーバー室': create_material("Server_Floor", (0.1, 0.1, 0.12), roughness=0.3),
    '休憩室': mat_wood_floor,
    '応接室': mat_wood_floor,
    '資料室': mat_carpet_gray,
    '役員室': create_material("Executive_Floor", (0.3, 0.2, 0.1), roughness=0.4),
    '秘書室': mat_carpet_gray,
    'ラウンジ': mat_wood_floor,
}

# 部屋レイアウト
room_layouts = {
    'level_1F': {
        'room_101': {'x': 1, 'y': 1, 'width': 7, 'depth': 6, 'name': '会議室101'},
        'room_102': {'x': 9, 'y': 1, 'width': 10, 'depth': 7, 'name': '事務室102'},
        'room_103': {'x': 20, 'y': 1, 'width': 5, 'depth': 5, 'name': '受付103'},
        'room_104': {'x': 1, 'y': 8, 'width': 6, 'depth': 5, 'name': '倉庫104'},
        'room_105': {'x': 8, 'y': 9, 'width': 8, 'depth': 6, 'name': 'サーバー室105'},
        'room_106': {'x': 17, 'y': 9, 'width': 8, 'depth': 6, 'name': '休憩室106'},
    },
    'level_2F': {
        'room_201': {'x': 1, 'y': 1, 'width': 14, 'depth': 10, 'name': '大会議室201'},
        'room_202': {'x': 16, 'y': 1, 'width': 7, 'depth': 6, 'name': '事務室202'},
        'room_203': {'x': 16, 'y': 8, 'width': 7, 'depth': 6, 'name': '事務室203'},
        'room_204': {'x': 24, 'y': 1, 'width': 4, 'depth': 6, 'name': '応接室204'},
        'room_205': {'x': 24, 'y': 8, 'width': 4, 'depth': 6, 'name': '資料室205'},
    },
    'level_3F': {
        'room_301': {'x': 1, 'y': 1, 'width': 12, 'depth': 8, 'name': '役員室301'},
        'room_302': {'x': 14, 'y': 1, 'width': 7, 'depth': 6, 'name': '秘書室302'},
        'room_303': {'x': 14, 'y': 8, 'width': 7, 'depth': 6, 'name': '会議室303'},
        'room_304': {'x': 22, 'y': 1, 'width': 6, 'depth': 13, 'name': 'ラウンジ304'},
    }
}

print("=== 超リアル建物モデル作成開始 ===")

# 1. 建物の基礎と地面
print("1. 基礎と地面を作成中...")
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, -0.5))
ground = bpy.context.active_object
ground.name = "Ground"
ground.scale = (BUILDING_WIDTH + 10, BUILDING_DEPTH + 10, 1)
ground.data.materials.append(mat_concrete_dark)

# 建物基礎
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, -0.15))
foundation = bpy.context.active_object
foundation.name = "Foundation"
foundation.scale = (BUILDING_WIDTH + 0.5, BUILDING_DEPTH + 0.5, 0.3)
foundation.data.materials.append(mat_concrete_light)

# 2. 各フロアを作成
print("2. フロアを作成中...")
for floor_idx, (floor_id, rooms) in enumerate(room_layouts.items()):
    floor_num = floor_id.replace('level_', '')
    z_base = floor_idx * FLOOR_HEIGHT
    
    print(f"   {floor_num}を作成中...")
    
    # フロアスラブ
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_base + 0.1))
    slab = bpy.context.active_object
    slab.name = f"Slab_{floor_num}"
    slab.scale = (BUILDING_WIDTH, BUILDING_DEPTH, 0.2)
    slab.data.materials.append(mat_concrete_light)
    
    # 天井（システム天井）
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_base + FLOOR_HEIGHT - 0.05))
    ceiling = bpy.context.active_object
    ceiling.name = f"Ceiling_{floor_num}"
    ceiling.scale = (BUILDING_WIDTH - 0.4, BUILDING_DEPTH - 0.4, 0.1)
    ceiling.data.materials.append(mat_ceiling_tile)
    
    # 外壁 - カーテンウォール（ガラス張り）
    # 南面（正面）- 大きなガラス窓
    for i in range(6):
        win_x = 2.5 + i * 4.5
        
        # ガラスパネル
        bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x, -0.02, z_base + FLOOR_HEIGHT/2))
        glass = bpy.context.active_object
        glass.name = f"Glass_S_{floor_num}_{i}"
        glass.scale = (4.0, 0.04, FLOOR_HEIGHT - 0.5)
        glass.data.materials.append(mat_glass_blue)
        
        # アルミフレーム（縦）
        for fx in [-2.0, 2.0]:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x + fx, -0.05, z_base + FLOOR_HEIGHT/2))
            frame = bpy.context.active_object
            frame.name = f"Frame_V_{floor_num}_{i}_{fx}"
            frame.scale = (0.08, 0.1, FLOOR_HEIGHT - 0.3)
            frame.data.materials.append(mat_metal_frame)
        
        # アルミフレーム（横）
        bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x, -0.05, z_base + FLOOR_HEIGHT - 0.2))
        frame_h = bpy.context.active_object
        frame_h.name = f"Frame_H_{floor_num}_{i}"
        frame_h.scale = (4.2, 0.1, 0.08)
        frame_h.data.materials.append(mat_metal_frame)
    
    # 北面（背面）- コンクリート壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH + 0.15, z_base + FLOOR_HEIGHT/2))
    wall_n = bpy.context.active_object
    wall_n.name = f"Wall_N_{floor_num}"
    wall_n.scale = (BUILDING_WIDTH, 0.3, FLOOR_HEIGHT)
    wall_n.data.materials.append(mat_concrete_light)
    
    # 東西面 - 部分的にガラス
    for side, x_pos in [('W', -0.15), ('E', BUILDING_WIDTH + 0.15)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_pos, BUILDING_DEPTH/2, z_base + FLOOR_HEIGHT/2))
        wall = bpy.context.active_object
        wall.name = f"Wall_{side}_{floor_num}"
        wall.scale = (0.3, BUILDING_DEPTH, FLOOR_HEIGHT)
        wall.data.materials.append(mat_concrete_light)
    
    # 各部屋を作成
    for room_id, room_data in rooms.items():
        x, y = room_data['x'], room_data['y']
        w, d = room_data['width'], room_data['depth']
        name = room_data['name']
        
        # 部屋の床（カーペット/フローリング）
        floor_mat = mat_carpet_gray
        for room_type, mat in room_floor_materials.items():
            if room_type in name:
                floor_mat = mat
                break
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + w/2, y + d/2, z_base + 0.22))
        room_floor = bpy.context.active_object
        room_floor.name = f"{room_id}_floor"
        room_floor.scale = (w - 0.1, d - 0.1, 0.02)
        room_floor.data.materials.append(floor_mat)
        
        # 内壁（石膏ボード）
        wall_h = FLOOR_HEIGHT - 0.8
        for wall_name, loc, scale in [
            ("front", (x + w/2, y, z_base + wall_h/2 + 0.2), (w, 0.12, wall_h)),
            ("back", (x + w/2, y + d, z_base + wall_h/2 + 0.2), (w, 0.12, wall_h)),
            ("left", (x, y + d/2, z_base + wall_h/2 + 0.2), (0.12, d, wall_h)),
            ("right", (x + w, y + d/2, z_base + wall_h/2 + 0.2), (0.12, d, wall_h)),
        ]:
            bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
            wall = bpy.context.active_object
            wall.name = f"{room_id}_wall_{wall_name}"
            wall.scale = scale
            wall.data.materials.append(mat_wall_white)
        
        # ドア（ガラス入り木製ドア）
        door_x = x + w/2
        bpy.ops.mesh.primitive_cube_add(size=1, location=(door_x, y - 0.06, z_base + 1.1))
        door = bpy.context.active_object
        door.name = f"{room_id}_door"
        door.scale = (0.9, 0.06, 2.1)
        door.data.materials.append(mat_door_wood)
        
        # ドアのガラス部分
        bpy.ops.mesh.primitive_cube_add(size=1, location=(door_x, y - 0.08, z_base + 1.5))
        door_glass = bpy.context.active_object
        door_glass.name = f"{room_id}_door_glass"
        door_glass.scale = (0.5, 0.02, 0.8)
        door_glass.data.materials.append(mat_door_glass)
        
        # ドアハンドル
        bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.15, location=(door_x + 0.35, y - 0.12, z_base + 1.0))
        handle = bpy.context.active_object
        handle.name = f"{room_id}_handle"
        handle.rotation_euler = (math.pi/2, 0, 0)
        handle.data.materials.append(mat_metal_silver)
        
        # === 設備機器 ===
        cx, cy = x + w/2, y + d/2
        
        # LED照明パネル（複数）
        num_lights = max(1, int(w * d / 15))
        for li in range(num_lights):
            lx = x + 1.5 + (li % 3) * 2.5
            ly = y + 1.5 + (li // 3) * 2.5
            if lx < x + w - 1 and ly < y + d - 1:
                bpy.ops.mesh.primitive_cube_add(size=1, location=(lx, ly, z_base + FLOOR_HEIGHT - 0.12))
                led = bpy.context.active_object
                led.name = f"{room_id}_led_{li}"
                led.scale = (0.6, 0.6, 0.03)
                led.data.materials.append(mat_led_panel)
        
        # 環境センサー（壁面）
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + 0.3, y + 0.15, z_base + 1.5))
        sensor = bpy.context.active_object
        sensor.name = f"{room_id}_env_sensor"
        sensor.scale = (0.08, 0.03, 0.12)
        sensor.data.materials.append(mat_sensor_green)
        
        # エアコン室内機
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, y + 0.2, z_base + 3.2))
        ac = bpy.context.active_object
        ac.name = f"{room_id}_ac"
        ac.scale = (1.2, 0.25, 0.35)
        ac.data.materials.append(mat_ac_unit)
        
        # エアコンの吹き出し口
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, y + 0.3, z_base + 3.0))
        ac_vent = bpy.context.active_object
        ac_vent.name = f"{room_id}_ac_vent"
        ac_vent.scale = (1.0, 0.08, 0.1)
        ac_vent.data.materials.append(mat_ac_vent)
        
        # スプリンクラー
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(cx, cy, z_base + FLOOR_HEIGHT - 0.08))
        sprinkler = bpy.context.active_object
        sprinkler.name = f"{room_id}_sprinkler"
        sprinkler.data.materials.append(mat_sprinkler)
        
        # 煙感知器
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.03, location=(cx + 1, cy + 1, z_base + FLOOR_HEIGHT - 0.08))
        smoke = bpy.context.active_object
        smoke.name = f"{room_id}_smoke_detector"
        smoke.data.materials.append(mat_smoke_detector)

# 3. 屋上設備
print("3. 屋上設備を作成中...")
roof_z = NUM_FLOORS * FLOOR_HEIGHT

# 屋上スラブ
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, roof_z + 0.15))
roof = bpy.context.active_object
roof.name = "Roof_Slab"
roof.scale = (BUILDING_WIDTH + 0.3, BUILDING_DEPTH + 0.3, 0.3)
roof.data.materials.append(mat_concrete_dark)

# 屋上機械室
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2 - 3, roof_z + 2))
penthouse = bpy.context.active_object
penthouse.name = "Penthouse"
penthouse.scale = (8, 5, 3.5)
penthouse.data.materials.append(mat_concrete_light)

# 室外機群
for i in range(4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(5 + i * 5, BUILDING_DEPTH - 3, roof_z + 1))
    outdoor_unit = bpy.context.active_object
    outdoor_unit.name = f"Outdoor_Unit_{i}"
    outdoor_unit.scale = (1.5, 0.8, 1.5)
    outdoor_unit.data.materials.append(mat_ac_unit)

# 4. エントランス
print("4. エントランスを作成中...")
# エントランスキャノピー
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, -2, 3.5))
canopy = bpy.context.active_object
canopy.name = "Entrance_Canopy"
canopy.scale = (8, 3, 0.15)
canopy.data.materials.append(mat_metal_frame)

# 自動ドア
for dx in [-1.5, 1.5]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2 + dx, -0.5, 1.2))
    auto_door = bpy.context.active_object
    auto_door.name = f"Auto_Door_{dx}"
    auto_door.scale = (1.2, 0.08, 2.3)
    auto_door.data.materials.append(mat_glass_tinted)

# 5. カメラとライティング
print("5. カメラとライティングを設定中...")
bpy.ops.object.camera_add(location=(50, -35, 25))
camera = bpy.context.active_object
camera.name = "Main_Camera"
camera.rotation_euler = (1.15, 0, 0.85)
bpy.context.scene.camera = camera

# サンライト
bpy.ops.object.light_add(type='SUN', location=(30, -20, 40))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 4
sun.data.angle = 0.02
sun.rotation_euler = (0.7, 0.3, 0.4)

# 環境光
bpy.ops.object.light_add(type='AREA', location=(15, 9, 20))
area = bpy.context.active_object
area.name = "Fill_Light"
area.data.energy = 800
area.data.size = 25

# 6. レンダリング設定
print("6. レンダリング設定...")
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.samples = 128
bpy.context.scene.render.resolution_x = 1920
bpy.context.scene.render.resolution_y = 1080

print("\n=== 超リアル建物モデル作成完了！ ===")
print(f"オブジェクト数: {len(bpy.data.objects)}")
'''
    return code

def main():
    print("超リアル建物モデルを作成中...")
    result = send_command_to_blender('execute_code', {'code': create_ultra_realistic_building()})
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
テクスチャ付き超リアル建物モデルを作成するスクリプト
"""
import socket
import json

def send_command_to_blender(command_type, params=None):
    """Blenderにコマンドを送信"""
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

def create_textured_building():
    """テクスチャ付き建物モデルを作成"""
    
    code = r'''
import bpy
import math

# 既存のオブジェクトを全て削除
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# === プロシージャルテクスチャ付きマテリアル作成関数 ===

def create_concrete_material(name, color=(0.5, 0.5, 0.52), scale=5.0):
    """コンクリートテクスチャ"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (800, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (500, 0)
    
    # ノイズテクスチャでコンクリートの質感
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-200, 100)
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.6
    
    # カラーランプ
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (0, 100)
    ramp.color_ramp.elements[0].color = (*[c * 0.8 for c in color], 1.0)
    ramp.color_ramp.elements[1].color = (*[c * 1.1 for c in color], 1.0)
    
    # バンプマップ
    bump = nodes.new('ShaderNodeBump')
    bump.location = (200, -100)
    bump.inputs['Strength'].default_value = 0.3
    
    # 座標
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-400, 0)
    
    links.new(coord.outputs['Object'], noise.inputs['Vector'])
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], principled.inputs['Base Color'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    
    principled.inputs['Roughness'].default_value = 0.85
    
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_glass_material(name, tint=(0.7, 0.85, 1.0), alpha=0.2):
    """ガラスマテリアル"""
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
    principled.inputs['Roughness'].default_value = 0.05
    principled.inputs['IOR'].default_value = 1.52
    principled.inputs['Alpha'].default_value = alpha
    principled.inputs['Specular IOR Level'].default_value = 0.5
    
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    mat.blend_method = 'BLEND'
    return mat

def create_metal_material(name, color=(0.8, 0.8, 0.82), roughness=0.3):
    """金属マテリアル"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (600, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (300, 0)
    principled.inputs['Base Color'].default_value = (*color, 1.0)
    principled.inputs['Metallic'].default_value = 0.95
    principled.inputs['Roughness'].default_value = roughness
    
    # アニソトロピック（ブラシ仕上げ）
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-100, -100)
    noise.inputs['Scale'].default_value = 100.0
    noise.inputs['Detail'].default_value = 2.0
    
    bump = nodes.new('ShaderNodeBump')
    bump.location = (100, -100)
    bump.inputs['Strength'].default_value = 0.05
    
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_wood_floor_material(name, color=(0.4, 0.25, 0.12)):
    """木目フローリング"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (800, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (500, 0)
    principled.inputs['Roughness'].default_value = 0.4
    
    # 木目パターン
    wave = nodes.new('ShaderNodeTexWave')
    wave.location = (-200, 100)
    wave.wave_type = 'BANDS'
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 8.0
    wave.inputs['Detail'].default_value = 3.0
    
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-200, -100)
    noise.inputs['Scale'].default_value = 50.0
    
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (100, 100)
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 0.3
    
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (0, 200)
    ramp.color_ramp.elements[0].color = (*[c * 0.7 for c in color], 1.0)
    ramp.color_ramp.elements[1].color = (*[c * 1.3 for c in color], 1.0)
    
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-400, 0)
    
    bump = nodes.new('ShaderNodeBump')
    bump.location = (300, -100)
    bump.inputs['Strength'].default_value = 0.1
    
    links.new(coord.outputs['Object'], wave.inputs['Vector'])
    links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], mix.inputs['Color1'])
    links.new(noise.outputs['Color'], mix.inputs['Color2'])
    links.new(mix.outputs['Color'], principled.inputs['Base Color'])
    links.new(wave.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_carpet_material(name, color=(0.15, 0.18, 0.25)):
    """カーペットテクスチャ"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (800, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (500, 0)
    principled.inputs['Roughness'].default_value = 0.95
    principled.inputs['Sheen Weight'].default_value = 0.3
    
    # カーペットのパイル
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    voronoi.location = (-200, 100)
    voronoi.inputs['Scale'].default_value = 100.0
    voronoi.feature = 'F1'
    
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-200, -50)
    noise.inputs['Scale'].default_value = 30.0
    noise.inputs['Detail'].default_value = 5.0
    
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (100, 100)
    mix.inputs['Fac'].default_value = 0.5
    mix.inputs['Color1'].default_value = (*[c * 0.9 for c in color], 1.0)
    mix.inputs['Color2'].default_value = (*[c * 1.1 for c in color], 1.0)
    
    bump = nodes.new('ShaderNodeBump')
    bump.location = (300, -100)
    bump.inputs['Strength'].default_value = 0.2
    
    links.new(voronoi.outputs['Distance'], mix.inputs['Fac'])
    links.new(mix.outputs['Color'], principled.inputs['Base Color'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_ceiling_tile_material(name):
    """システム天井タイル"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (800, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (500, 0)
    principled.inputs['Base Color'].default_value = (0.92, 0.92, 0.9, 1.0)
    principled.inputs['Roughness'].default_value = 0.7
    
    # 天井タイルの穴パターン
    voronoi = nodes.new('ShaderNodeTexVoronoi')
    voronoi.location = (-200, 0)
    voronoi.inputs['Scale'].default_value = 50.0
    
    bump = nodes.new('ShaderNodeBump')
    bump.location = (200, -100)
    bump.inputs['Strength'].default_value = 0.15
    
    links.new(voronoi.outputs['Distance'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_wall_material(name):
    """壁紙/塗装壁"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (600, 0)
    
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (300, 0)
    principled.inputs['Base Color'].default_value = (0.95, 0.95, 0.93, 1.0)
    principled.inputs['Roughness'].default_value = 0.6
    
    # 微細なテクスチャ
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-100, -100)
    noise.inputs['Scale'].default_value = 200.0
    noise.inputs['Detail'].default_value = 3.0
    
    bump = nodes.new('ShaderNodeBump')
    bump.location = (100, -100)
    bump.inputs['Strength'].default_value = 0.02
    
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

def create_led_material(name):
    """LED照明"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    emission = nodes.new('ShaderNodeEmission')
    emission.location = (100, 0)
    emission.inputs['Color'].default_value = (1.0, 0.98, 0.95, 1.0)
    emission.inputs['Strength'].default_value = 5.0
    
    links.new(emission.outputs['Emission'], output.inputs['Surface'])
    return mat

# 建物パラメータ
BUILDING_WIDTH = 30.0
BUILDING_DEPTH = 18.0
FLOOR_HEIGHT = 4.0
NUM_FLOORS = 3

print("=== テクスチャ付き建物モデル作成開始 ===")

# マテリアル作成
print("1. マテリアルを作成中...")
mat_concrete_ext = create_concrete_material("Concrete_Exterior", (0.55, 0.55, 0.58), 3.0)
mat_concrete_int = create_concrete_material("Concrete_Interior", (0.7, 0.7, 0.72), 5.0)
mat_glass = create_glass_material("Glass_Blue", (0.6, 0.8, 1.0), 0.15)
mat_glass_tinted = create_glass_material("Glass_Tinted", (0.3, 0.35, 0.4), 0.3)
mat_metal_dark = create_metal_material("Metal_Dark", (0.12, 0.12, 0.15), 0.25)
mat_metal_silver = create_metal_material("Metal_Silver", (0.85, 0.85, 0.88), 0.35)
mat_wood = create_wood_floor_material("Wood_Floor", (0.45, 0.28, 0.15))
mat_carpet_blue = create_carpet_material("Carpet_Blue", (0.12, 0.15, 0.28))
mat_carpet_gray = create_carpet_material("Carpet_Gray", (0.35, 0.35, 0.38))
mat_ceiling = create_ceiling_tile_material("Ceiling_Tile")
mat_wall = create_wall_material("Wall_Paint")
mat_led = create_led_material("LED_Light")

# 部屋タイプ別床材
room_floors = {
    '会議室': mat_carpet_blue,
    '大会議室': mat_carpet_blue,
    '事務室': mat_carpet_gray,
    '受付': mat_wood,
    '倉庫': mat_concrete_int,
    'サーバー室': create_concrete_material("Server_Floor", (0.15, 0.15, 0.18), 8.0),
    '休憩室': mat_wood,
    '応接室': mat_wood,
    '資料室': mat_carpet_gray,
    '役員室': create_wood_floor_material("Executive_Floor", (0.35, 0.2, 0.1)),
    '秘書室': mat_carpet_gray,
    'ラウンジ': mat_wood,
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

# 2. 地面と基礎
print("2. 地面と基礎を作成中...")
bpy.ops.mesh.primitive_plane_add(size=60, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, -0.01))
ground = bpy.context.active_object
ground.name = "Ground"
ground.data.materials.append(create_concrete_material("Ground_Concrete", (0.4, 0.4, 0.42), 2.0))

bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, -0.15))
foundation = bpy.context.active_object
foundation.name = "Foundation"
foundation.scale = (BUILDING_WIDTH + 0.6, BUILDING_DEPTH + 0.6, 0.3)
foundation.data.materials.append(mat_concrete_ext)

# 3. 各フロアを作成
print("3. フロアを作成中...")
for floor_idx, (floor_id, rooms) in enumerate(room_layouts.items()):
    floor_num = floor_id.replace('level_', '')
    z_base = floor_idx * FLOOR_HEIGHT
    
    print(f"   {floor_num}を作成中...")
    
    # フロアスラブ
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_base + 0.1))
    slab = bpy.context.active_object
    slab.name = f"Slab_{floor_num}"
    slab.scale = (BUILDING_WIDTH, BUILDING_DEPTH, 0.2)
    slab.data.materials.append(mat_concrete_int)
    
    # 天井
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, z_base + FLOOR_HEIGHT - 0.05))
    ceiling = bpy.context.active_object
    ceiling.name = f"Ceiling_{floor_num}"
    ceiling.scale = (BUILDING_WIDTH - 0.4, BUILDING_DEPTH - 0.4, 0.1)
    ceiling.data.materials.append(mat_ceiling)
    
    # カーテンウォール（南面）
    for i in range(6):
        win_x = 2.5 + i * 4.5
        
        # ガラス
        bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x, -0.02, z_base + FLOOR_HEIGHT/2))
        glass = bpy.context.active_object
        glass.name = f"Glass_S_{floor_num}_{i}"
        glass.scale = (4.0, 0.04, FLOOR_HEIGHT - 0.5)
        glass.data.materials.append(mat_glass)
        
        # フレーム（縦）
        for fx in [-2.0, 2.0]:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x + fx, -0.05, z_base + FLOOR_HEIGHT/2))
            frame = bpy.context.active_object
            frame.name = f"Frame_V_{floor_num}_{i}_{fx}"
            frame.scale = (0.08, 0.1, FLOOR_HEIGHT - 0.3)
            frame.data.materials.append(mat_metal_dark)
        
        # フレーム（横）
        bpy.ops.mesh.primitive_cube_add(size=1, location=(win_x, -0.05, z_base + FLOOR_HEIGHT - 0.2))
        frame_h = bpy.context.active_object
        frame_h.name = f"Frame_H_{floor_num}_{i}"
        frame_h.scale = (4.2, 0.1, 0.08)
        frame_h.data.materials.append(mat_metal_dark)
    
    # 外壁
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH + 0.15, z_base + FLOOR_HEIGHT/2))
    wall_n = bpy.context.active_object
    wall_n.name = f"Wall_N_{floor_num}"
    wall_n.scale = (BUILDING_WIDTH, 0.3, FLOOR_HEIGHT)
    wall_n.data.materials.append(mat_concrete_ext)
    
    for side, x_pos in [('W', -0.15), ('E', BUILDING_WIDTH + 0.15)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_pos, BUILDING_DEPTH/2, z_base + FLOOR_HEIGHT/2))
        wall = bpy.context.active_object
        wall.name = f"Wall_{side}_{floor_num}"
        wall.scale = (0.3, BUILDING_DEPTH, FLOOR_HEIGHT)
        wall.data.materials.append(mat_concrete_ext)
    
    # 各部屋
    for room_id, room_data in rooms.items():
        x, y = room_data['x'], room_data['y']
        w, d = room_data['width'], room_data['depth']
        name = room_data['name']
        
        # 床
        floor_mat = mat_carpet_gray
        for room_type, mat in room_floors.items():
            if room_type in name:
                floor_mat = mat
                break
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + w/2, y + d/2, z_base + 0.22))
        room_floor = bpy.context.active_object
        room_floor.name = f"{room_id}_floor"
        room_floor.scale = (w - 0.1, d - 0.1, 0.02)
        room_floor.data.materials.append(floor_mat)
        
        # 内壁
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
            wall.data.materials.append(mat_wall)
        
        # LED照明
        cx, cy = x + w/2, y + d/2
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, z_base + FLOOR_HEIGHT - 0.12))
        led = bpy.context.active_object
        led.name = f"{room_id}_led"
        led.scale = (min(w-1, 1.2), min(d-1, 0.6), 0.03)
        led.data.materials.append(mat_led)

# 4. 屋上
print("4. 屋上を作成中...")
roof_z = NUM_FLOORS * FLOOR_HEIGHT
bpy.ops.mesh.primitive_cube_add(size=1, location=(BUILDING_WIDTH/2, BUILDING_DEPTH/2, roof_z + 0.15))
roof = bpy.context.active_object
roof.name = "Roof"
roof.scale = (BUILDING_WIDTH + 0.3, BUILDING_DEPTH + 0.3, 0.3)
roof.data.materials.append(mat_concrete_ext)

# 5. カメラとライト
print("5. カメラとライトを設定中...")
bpy.ops.object.camera_add(location=(50, -35, 25))
camera = bpy.context.active_object
camera.name = "Camera"
camera.rotation_euler = (1.15, 0, 0.85)
bpy.context.scene.camera = camera

bpy.ops.object.light_add(type='SUN', location=(30, -20, 40))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 5
sun.rotation_euler = (0.7, 0.3, 0.4)

# 6. レンダリング設定
print("6. レンダリング設定...")
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.samples = 256
bpy.context.scene.render.resolution_x = 1920
bpy.context.scene.render.resolution_y = 1080

print("\n=== テクスチャ付き建物モデル作成完了！ ===")
print(f"オブジェクト数: {len(bpy.data.objects)}")
print(f"マテリアル数: {len(bpy.data.materials)}")
'''
    return code

def main():
    print("テクスチャ付き建物モデルを作成中...")
    result = send_command_to_blender('execute_code', {'code': create_textured_building()})
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()

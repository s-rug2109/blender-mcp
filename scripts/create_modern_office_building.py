"""
現代的な3階建てオフィスビルを完全再現するスクリプト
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

def create_modern_office():
    code = r'''
import bpy
import math
import json

# Load building structure data
with open('/Users/takanoseiya/blender-mcp/building_structure.json', 'r', encoding='utf-8') as f:
    building_data = json.load(f)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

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

def create_textured_mat(name, color, scale=10.0, bump_strength=0.1):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (600, 0)
    principled = nodes.new('ShaderNodeBsdfPrincipled')
    principled.location = (300, 0)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-100, 0)
    noise.inputs['Scale'].default_value = scale
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (100, 100)
    ramp.color_ramp.elements[0].color = (*[c*0.9 for c in color], 1.0)
    ramp.color_ramp.elements[1].color = (*[c*1.1 for c in color], 1.0)
    bump = nodes.new('ShaderNodeBump')
    bump.location = (100, -100)
    bump.inputs['Strength'].default_value = bump_strength
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], principled.inputs['Base Color'])
    links.new(noise.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], principled.inputs['Normal'])
    links.new(principled.outputs['BSDF'], output.inputs['Surface'])
    return mat

# パラメータ
W, D, H = 32.0, 20.0, 4.2

print("=== 現代オフィスビル作成 ===")

# マテリアル
mat_acp = create_mat("ACP_Silver", (0.78, 0.80, 0.84), metallic=0.85, roughness=0.15)
mat_acp_dark = create_mat("ACP_Dark", (0.2, 0.2, 0.22), metallic=0.85, roughness=0.2)
mat_glass = create_mat("Glass", (0.15, 0.25, 0.35), roughness=0.0, alpha=0.12)
mat_mullion = create_mat("Mullion", (0.08, 0.06, 0.05), metallic=0.9, roughness=0.25)
mat_tile = create_textured_mat("Tile", (0.9, 0.88, 0.85), scale=5.0, bump_strength=0.05)
mat_oak = create_textured_mat("Oak", (0.4, 0.25, 0.12), scale=3.0, bump_strength=0.08)
mat_carpet_navy = create_textured_mat("Carpet_Navy", (0.12, 0.14, 0.22), scale=50.0, bump_strength=0.15)
mat_carpet_gray = create_textured_mat("Carpet_Gray", (0.3, 0.3, 0.32), scale=50.0, bump_strength=0.15)
mat_wall = create_mat("Wall", (0.96, 0.96, 0.94), roughness=0.55)
mat_ceiling = create_textured_mat("Ceiling", (0.95, 0.95, 0.93), scale=80.0, bump_strength=0.2)
mat_led = create_mat("LED", (1.0, 0.97, 0.92), emission=(1.0, 0.97, 0.92))
mat_ss = create_mat("SS", (0.85, 0.85, 0.88), metallic=1.0, roughness=0.2)
mat_asphalt = create_textured_mat("Asphalt", (0.1, 0.1, 0.12), scale=15.0, bump_strength=0.4)
mat_sensor = create_mat("Sensor", (0.1, 0.6, 0.2), metallic=0.4, roughness=0.3, emission=(0.0, 0.8, 0.2))
mat_ac = create_mat("AC", (0.95, 0.95, 0.95), metallic=0.3, roughness=0.4)

room_floors = {
    '会議室': mat_carpet_navy, '大会議室': mat_carpet_navy, '事務室': mat_carpet_gray,
    '受付': mat_tile, '倉庫': mat_tile, 'サーバー室': mat_tile,
    '休憩室': mat_oak, '応接室': mat_oak, '資料室': mat_carpet_gray,
    '役員室': mat_oak, '秘書室': mat_carpet_gray, 'ラウンジ': mat_oak,
}

# Create room layout from JSON data
rooms = {'1F': [], '2F': [], '3F': []}
room_positions = {
    'room_101': {'x': 1.5, 'y': 1.5, 'w': 8, 'd': 7},
    'room_102': {'x': 10.5, 'y': 1.5, 'w': 11, 'd': 8},
    'room_103': {'x': 22.5, 'y': 1.5, 'w': 6, 'd': 6},
    'room_104': {'x': 1.5, 'y': 10, 'w': 7, 'd': 6},
    'room_105': {'x': 9.5, 'y': 11, 'w': 9, 'd': 6},
    'room_106': {'x': 19.5, 'y': 11, 'w': 9, 'd': 6},
    'room_201': {'x': 1.5, 'y': 1.5, 'w': 16, 'd': 12},
    'room_202': {'x': 18.5, 'y': 1.5, 'w': 8, 'd': 7},
    'room_203': {'x': 18.5, 'y': 10, 'w': 8, 'd': 7},
    'room_204': {'x': 27.5, 'y': 1.5, 'w': 3, 'd': 7},
    'room_205': {'x': 27.5, 'y': 10, 'w': 3, 'd': 7},
    'room_301': {'x': 1.5, 'y': 1.5, 'w': 14, 'd': 10},
    'room_302': {'x': 16.5, 'y': 1.5, 'w': 8, 'd': 7},
    'room_303': {'x': 16.5, 'y': 10, 'w': 8, 'd': 7},
    'room_304': {'x': 25.5, 'y': 1.5, 'w': 5, 'd': 15},
}

# Build rooms dict from JSON data
for room in building_data['rooms']:
    level = room['parent'].replace('level_', '')
    if room['id'] in room_positions:
        pos = room_positions[room['id']]
        rooms[level].append({
            'id': room['id'],
            'x': pos['x'], 'y': pos['y'], 'w': pos['w'], 'd': pos['d'],
            'name': room['name']
        })

# 敷地 - Use TwinMaker entity IDs
print("1. 敷地作成...")
bpy.ops.mesh.primitive_plane_add(size=80, location=(W/2, D/2, -0.02))
bpy.context.active_object.name = "site_tokyo_001"
bpy.context.active_object.data.materials.append(mat_asphalt)

bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, -3, -0.01))
sw = bpy.context.active_object
sw.name = "sidewalk_main"
sw.scale = (W+4, 4, 0.02)
sw.data.materials.append(mat_tile)

# 基礎
bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, 0.15))
f = bpy.context.active_object
f.name = "building_A"
f.scale = (W+0.4, D+0.4, 0.3)
f.data.materials.append(mat_tile)

# フロア
print("2. フロア作成...")
for fi, (fn, room_list) in enumerate(rooms.items()):
    z = fi * H + 0.3
    print(f"   {fn}...")
    
    # スラブ - Use TwinMaker level IDs
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, z+0.1))
    s = bpy.context.active_object
    s.name = f"level_{fn}"
    s.scale = (W, D, 0.2)
    s.data.materials.append(mat_tile)
    
    # 天井
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, z+H-0.15))
    c = bpy.context.active_object
    c.name = f"ceiling_{fn}"
    c.scale = (W-0.6, D-0.6, 0.1)
    c.data.materials.append(mat_ceiling)
    
    # カーテンウォール（南面）
    gw, mw = 2.4, 0.08
    np = int(W / (gw + mw))
    for i in range(np):
        px = 1.2 + i * (gw + mw)
        
        # スパンドレル
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, -0.02, z+0.7))
        sp = bpy.context.active_object
        sp.name = f"spandrel_{fn}_{i:03d}"
        sp.scale = (gw, 0.04, 1.0)
        sp.data.materials.append(mat_acp_dark)
        
        # ガラス
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, -0.02, z+2.55))
        g = bpy.context.active_object
        g.name = f"glass_{fn}_{i:03d}"
        g.scale = (gw, 0.03, 2.7)
        g.data.materials.append(mat_glass)
        
        # マリオン縦
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px-gw/2-mw/2, -0.04, z+H/2))
        mv = bpy.context.active_object
        mv.name = f"mullion_v_{fn}_{i:03d}"
        mv.scale = (mw, 0.06, H-0.2)
        mv.data.materials.append(mat_mullion)
        
        # マリオン横
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, -0.04, z+1.2))
        mh = bpy.context.active_object
        mh.name = f"mullion_h_{fn}_{i:03d}"
        mh.scale = (gw+mw, 0.06, mw)
        mh.data.materials.append(mat_mullion)
    
    # 北面（アルミパネル）
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D+0.15, z+H/2))
    wn = bpy.context.active_object
    wn.name = f"wall_north_{fn}"
    wn.scale = (W, 0.3, H)
    wn.data.materials.append(mat_acp)
    
    # 東西面
    for side, xp in [('west', -0.15), ('east', W+0.15)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(xp, D/2, z+H/2))
        w = bpy.context.active_object
        w.name = f"wall_{side}_{fn}"
        w.scale = (0.3, D, H)
        w.data.materials.append(mat_acp)
    
    # 部屋作成
    for room in room_list:
        room_id = room['id']
        x, y, w, d = room['x'], room['y'], room['w'], room['d']
        
        # 部屋フロア
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2, y+d/2, z+0.21))
        rf = bpy.context.active_object
        rf.name = room_id
        rf.scale = (w, d, 0.02)
        
        # 部屋タイプに応じたマテリアル適用
        room_type = room['name'].split('室')[0] if '室' in room['name'] else room['name'][:2]
        if room_type in room_floors:
            rf.data.materials.append(room_floors[room_type])
        else:
            rf.data.materials.append(mat_carpet_gray)
        
        # 設備配置（センサー、照明、空調）
        # センサー
        for sensor in building_data['equipment']['sensors']:
            if sensor['parent'] == room_id:
                bpy.ops.mesh.primitive_cube_add(size=0.1, location=(x+w*0.8, y+d*0.8, z+H-0.3))
                s = bpy.context.active_object
                s.name = sensor['id']
                s.data.materials.append(mat_sensor)
        
        # 照明
        for light in building_data['equipment']['lighting']:
            if light['parent'] == room_id:
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2, y+d/2, z+H-0.2))
                l = bpy.context.active_object
                l.name = light['id']
                l.scale = (min(w*0.6, 2.0), min(d*0.6, 2.0), 0.05)
                l.data.materials.append(mat_led)
        
        # 空調
        for pac in building_data['equipment']['pac']:
            if pac['parent'] == room_id:
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w*0.9, y+d*0.1, z+H-0.4))
                a = bpy.context.active_object
                a.name = pac['id']
                a.scale = (0.6, 0.3, 0.2)
                a.data.materials.append(mat_ac)
        
    
    # 部屋
    for r in room_list:
        x, y, w, d = r['x'], r['y'], r['w'], r['d']
        name = r['name']
        rid = r['id']
        
        # 床
        fm = mat_carpet_gray
        for rt, m in room_floors.items():
            if rt in name:
                fm = m
                break
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2, y+d/2, z+0.22))
        rf = bpy.context.active_object
        rf.name = f"{rid}_floor"
        rf.scale = (w-0.1, d-0.1, 0.02)
        rf.data.materials.append(fm)
        
        # 壁
        wh = H - 0.8
        for wn, loc, sc in [
            ("front", (x+w/2, y, z+wh/2+0.2), (w, 0.12, wh)),
            ("back", (x+w/2, y+d, z+wh/2+0.2), (w, 0.12, wh)),
            ("left", (x, y+d/2, z+wh/2+0.2), (0.12, d, wh)),
            ("right", (x+w, y+d/2, z+wh/2+0.2), (0.12, d, wh)),
        ]:
            bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
            wa = bpy.context.active_object
            wa.name = f"{rid}_wall_{wn}"
            wa.scale = sc
            wa.data.materials.append(mat_wall)
        
        # ドア
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x+w/2, y-0.06, z+1.1))
        dr = bpy.context.active_object
        dr.name = f"{rid}_door"
        dr.scale = (0.9, 0.06, 2.1)
        dr.data.materials.append(mat_oak)
        
        # LED照明
        cx, cy = x+w/2, y+d/2
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, z+H-0.18))
        led = bpy.context.active_object
        led.name = f"{rid}_led"
        led.scale = (min(w-1, 1.2), min(d-1, 0.6), 0.03)
        led.data.materials.append(mat_led)
        
        # センサー
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(x+0.3, y+0.15, z+1.5))
        se = bpy.context.active_object
        se.name = f"{rid}_sensor"
        se.data.materials.append(mat_sensor)
        
        # エアコン
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, y+0.2, z+3.5))
        ac = bpy.context.active_object
        ac.name = f"{rid}_ac"
        ac.scale = (1.2, 0.25, 0.35)
        ac.data.materials.append(mat_ac)

# 屋上
print("3. 屋上...")
rz = 3 * H + 0.3
bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2, rz+0.15))
roof = bpy.context.active_object
roof.name = "Roof"
roof.scale = (W+0.3, D+0.3, 0.3)
roof.data.materials.append(mat_acp)

# 屋上機械室
bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, D/2-3, rz+2))
ph = bpy.context.active_object
ph.name = "Penthouse"
ph.scale = (8, 5, 3.5)
ph.data.materials.append(mat_acp)

# 室外機
for i in range(4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(5+i*6, D-3, rz+1))
    ou = bpy.context.active_object
    ou.name = f"OutdoorUnit_{i}"
    ou.scale = (1.5, 0.8, 1.5)
    ou.data.materials.append(mat_ac)

# エントランス
print("4. エントランス...")
bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2, -2, 3.5))
canopy = bpy.context.active_object
canopy.name = "Canopy"
canopy.scale = (10, 4, 0.15)
canopy.data.materials.append(mat_ss)

# 自動ドア
for dx in [-2, 2]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(W/2+dx, -0.5, 1.2))
    ad = bpy.context.active_object
    ad.name = f"AutoDoor_{dx}"
    ad.scale = (1.5, 0.08, 2.3)
    ad.data.materials.append(mat_glass)

# カードリーダーとドアセンサーの配置（JSONのparentとは別にスクリプト内でマッピング）
print("6. カードリーダー・ドアセンサー...")

# カードリーダーの配置位置マッピング
card_reader_positions = {
    'card_reader_main': {'x': W/2+3, 'y': -0.5, 'z': 1.2},  # メインエントランス
    'card_reader_srv': {'x': 14, 'y': 11, 'z': 1.2},  # サーバールーム（room_105付近）
    'card_reader_mtg_b': {'x': 20, 'y': 10, 'z': 8.7+1.2},  # 会議室B（3F room_303付近）
    'card_reader_wh': {'x': 5, 'y': 10, 'z': 1.2},  # 倉庫（room_104付近）
    'card_reader_office': {'x': 16, 'y': 1.5, 'z': 1.2},  # オフィス入口（room_102付近）
    'card_reader_mtg_a': {'x': 5.5, 'y': 1.5, 'z': 1.2},  # 会議室A（room_101付近）
    'card_reader_sec': {'x': 24, 'y': 11, 'z': 1.2},  # 防災センター（room_106付近）
    'card_reader_exec': {'x': 8.5, 'y': 1.5, 'z': 8.7+1.2},  # 役員室エリア（3F room_301付近）
}

for card_reader in building_data['equipment'].get('card_readers', []):
    cr_id = card_reader['id']
    if cr_id in card_reader_positions:
        pos = card_reader_positions[cr_id]
        bpy.ops.mesh.primitive_cube_add(size=1, location=(pos['x'], pos['y'], pos['z']))
        cr = bpy.context.active_object
        cr.name = cr_id
        cr.scale = (0.08, 0.02, 0.12)
        cr.data.materials.append(mat_sensor)

# ドアセンサーの配置位置マッピング
door_sensor_positions = {
    'door_sensor_srv': {'x': 14, 'y': 11, 'z': 2.3},  # サーバールーム
    'door_sensor_wh': {'x': 5, 'y': 10, 'z': 2.3},  # 倉庫
    'door_sensor_main': {'x': W/2, 'y': -0.5, 'z': 2.3},  # メインエントランス
}

for door_sensor in building_data['equipment'].get('door_sensors', []):
    ds_id = door_sensor['id']
    if ds_id in door_sensor_positions:
        pos = door_sensor_positions[ds_id]
        bpy.ops.mesh.primitive_cube_add(size=1, location=(pos['x'], pos['y'], pos['z']))
        ds = bpy.context.active_object
        ds.name = ds_id
        ds.scale = (0.15, 0.03, 0.05)
        ds.data.materials.append(mat_sensor)

# カメラ
print("5. カメラ・ライト...")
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

bpy.ops.object.light_add(type='AREA', location=(W/2, D/2, 20))
area = bpy.context.active_object
area.name = "AreaLight"
area.data.energy = 1000
area.data.size = 30

# レンダリング設定
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.samples = 256
bpy.context.scene.render.resolution_x = 1920
bpy.context.scene.render.resolution_y = 1080

print("\n=== 完了！ ===")
print(f"オブジェクト数: {len(bpy.data.objects)}")
print(f"マテリアル数: {len(bpy.data.materials)}")
'''
    return code

def main():
    print("現代オフィスビルを作成中...")
    result = send_command_to_blender('execute_code', {'code': create_modern_office()})
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()

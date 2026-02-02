#!/usr/bin/env python3
import socket
import json

def send_command_to_blender(command_type, params=None):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(30)
        sock.connect(('localhost', 9876))
        
        command = {
            'type': command_type,
            'params': params or {}
        }
        
        sock.sendall(json.dumps(command).encode('utf-8'))
        response = sock.recv(8192)
        sock.close()
        
        return json.loads(response.decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

# 雪だるまを作成するPythonコード
snowman_code = '''
import bpy

# 既存のCubeを削除
if "Cube" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["Cube"], do_unlink=True)

# 白い雪のマテリアルを作成
snow_material = bpy.data.materials.new(name="Snow")
snow_material.use_nodes = True
nodes = snow_material.node_tree.nodes
principled = nodes.get("Principled BSDF")
if principled:
    principled.inputs["Base Color"].default_value = (0.95, 0.95, 0.98, 1.0)
    principled.inputs["Roughness"].default_value = 0.8
    principled.inputs["Subsurface Weight"].default_value = 0.3

# 黒いボタン/目のマテリアル
black_material = bpy.data.materials.new(name="Black")
black_material.use_nodes = True
nodes = black_material.node_tree.nodes
principled = nodes.get("Principled BSDF")
if principled:
    principled.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)

# オレンジの鼻のマテリアル
orange_material = bpy.data.materials.new(name="Orange")
orange_material.use_nodes = True
nodes = orange_material.node_tree.nodes
principled = nodes.get("Principled BSDF")
if principled:
    principled.inputs["Base Color"].default_value = (1.0, 0.4, 0.0, 1.0)

# 下の球体（体）
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(0, 0, 1.2), segments=32, ring_count=16)
body = bpy.context.active_object
body.name = "Snowman_Body"
body.data.materials.append(snow_material)

# 中の球体（胴体）
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(0, 0, 2.8), segments=32, ring_count=16)
torso = bpy.context.active_object
torso.name = "Snowman_Torso"
torso.data.materials.append(snow_material)

# 上の球体（頭）
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(0, 0, 4.0), segments=32, ring_count=16)
head = bpy.context.active_object
head.name = "Snowman_Head"
head.data.materials.append(snow_material)

# 左目
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(-0.2, -0.5, 4.2), segments=16, ring_count=8)
left_eye = bpy.context.active_object
left_eye.name = "Snowman_LeftEye"
left_eye.data.materials.append(black_material)

# 右目
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.2, -0.5, 4.2), segments=16, ring_count=8)
right_eye = bpy.context.active_object
right_eye.name = "Snowman_RightEye"
right_eye.data.materials.append(black_material)

# 鼻（にんじん）
bpy.ops.mesh.primitive_cone_add(radius1=0.1, depth=0.5, location=(0, -0.65, 4.0), rotation=(1.5708, 0, 0))
nose = bpy.context.active_object
nose.name = "Snowman_Nose"
nose.data.materials.append(orange_material)

# ボタン（胴体）
for i, z in enumerate([2.5, 2.8, 3.1]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, -0.85, z), segments=16, ring_count=8)
    button = bpy.context.active_object
    button.name = f"Snowman_Button_{i+1}"
    button.data.materials.append(black_material)

# カメラを調整
camera = bpy.data.objects.get("Camera")
if camera:
    camera.location = (5, -5, 4)
    camera.rotation_euler = (1.1, 0, 0.8)

# ライトを調整
light = bpy.data.objects.get("Light")
if light:
    light.location = (3, -3, 6)
    light.data.energy = 1000

print("雪だるまが作成されました！")
'''

if __name__ == '__main__':
    print("雪だるまを作成中...")
    result = send_command_to_blender('execute_code', {'code': snowman_code})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # シーン情報を取得
    print("\n更新されたシーン情報:")
    scene_result = send_command_to_blender('get_scene_info')
    print(json.dumps(scene_result, indent=2, ensure_ascii=False))

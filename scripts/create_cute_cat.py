#!/usr/bin/env python3
"""
かわいいにゃんこをBlenderで作成するスクリプト
Blender MCPアドオンに接続して実行します
"""

import socket
import json

def send_command(sock, command_type, params=None):
    """Blenderにコマンドを送信"""
    command = {
        "type": command_type,
        "params": params or {}
    }
    sock.sendall(json.dumps(command).encode('utf-8'))
    
    # レスポンスを受信
    response_data = b""
    while True:
        chunk = sock.recv(8192)
        if not chunk:
            break
        response_data += chunk
        try:
            return json.loads(response_data.decode('utf-8'))
        except json.JSONDecodeError:
            continue
    return json.loads(response_data.decode('utf-8'))

def create_cute_cat():
    """かわいいにゃんこを作成"""
    
    # Blenderに接続
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("localhost", 9876))
    sock.settimeout(60)
    
    print("Blenderに接続しました！")
    
    # シーンをクリア
    clear_code = """
import bpy

# 全てのオブジェクトを削除
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# コレクションをクリア
for collection in bpy.data.collections:
    bpy.data.collections.remove(collection)

print("シーンをクリアしました")
"""
    
    result = send_command(sock, "execute_code", {"code": clear_code})
    print(f"シーンクリア: {result}")
    
    # かわいいにゃんこを作成するコード
    cat_code = '''
import bpy
import math

# マテリアルを作成する関数（Blender 4.x対応）
def create_material(name, color, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    
    # Principled BSDFノードを探す（名前が異なる場合があるため）
    bsdf = None
    for node in nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break
    
    if bsdf is None:
        # ノードが見つからない場合は作成
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
    
    # Blender 4.x では入力名が変更されている
    # Base Color または Color を試す
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = color
    elif "Color" in bsdf.inputs:
        bsdf.inputs["Color"].default_value = color
    
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    
    return mat

# にゃんこの色（オレンジ系の茶トラ）
cat_color = (0.9, 0.6, 0.3, 1.0)  # オレンジ
pink_color = (1.0, 0.7, 0.75, 1.0)  # ピンク（鼻、耳の内側）
white_color = (1.0, 1.0, 1.0, 1.0)  # 白（目）
black_color = (0.05, 0.05, 0.05, 1.0)  # 黒（瞳）

# マテリアル作成
cat_mat = create_material("CatFur", cat_color, 0.8)
pink_mat = create_material("CatPink", pink_color, 0.6)
white_mat = create_material("CatWhite", white_color, 0.3)
black_mat = create_material("CatBlack", black_color, 0.5)

# ===== 体 =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 1))
body = bpy.context.active_object
body.name = "Cat_Body"
body.scale = (0.8, 1.0, 0.7)
body.data.materials.append(cat_mat)

# ===== 頭 =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.7, location=(0, 1.2, 1.8))
head = bpy.context.active_object
head.name = "Cat_Head"
head.scale = (1.0, 0.9, 0.95)
head.data.materials.append(cat_mat)

# ===== 耳（左） =====
bpy.ops.mesh.primitive_cone_add(radius1=0.25, depth=0.5, location=(-0.35, 1.1, 2.5))
ear_left = bpy.context.active_object
ear_left.name = "Cat_Ear_Left"
ear_left.rotation_euler = (0.3, -0.2, 0)
ear_left.data.materials.append(cat_mat)

# 耳の内側（左）
bpy.ops.mesh.primitive_cone_add(radius1=0.15, depth=0.3, location=(-0.32, 1.15, 2.45))
ear_inner_left = bpy.context.active_object
ear_inner_left.name = "Cat_Ear_Inner_Left"
ear_inner_left.rotation_euler = (0.3, -0.2, 0)
ear_inner_left.data.materials.append(pink_mat)

# ===== 耳（右） =====
bpy.ops.mesh.primitive_cone_add(radius1=0.25, depth=0.5, location=(0.35, 1.1, 2.5))
ear_right = bpy.context.active_object
ear_right.name = "Cat_Ear_Right"
ear_right.rotation_euler = (0.3, 0.2, 0)
ear_right.data.materials.append(cat_mat)

# 耳の内側（右）
bpy.ops.mesh.primitive_cone_add(radius1=0.15, depth=0.3, location=(0.32, 1.15, 2.45))
ear_inner_right = bpy.context.active_object
ear_inner_right.name = "Cat_Ear_Inner_Right"
ear_inner_right.rotation_euler = (0.3, 0.2, 0)
ear_inner_right.data.materials.append(pink_mat)

# ===== 目（左） =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(-0.22, 1.75, 1.95))
eye_left = bpy.context.active_object
eye_left.name = "Cat_Eye_Left"
eye_left.scale = (0.8, 0.5, 1.0)
eye_left.data.materials.append(white_mat)

# 瞳（左）
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(-0.22, 1.85, 1.95))
pupil_left = bpy.context.active_object
pupil_left.name = "Cat_Pupil_Left"
pupil_left.scale = (0.8, 0.5, 1.2)
pupil_left.data.materials.append(black_mat)

# ===== 目（右） =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0.22, 1.75, 1.95))
eye_right = bpy.context.active_object
eye_right.name = "Cat_Eye_Right"
eye_right.scale = (0.8, 0.5, 1.0)
eye_right.data.materials.append(white_mat)

# 瞳（右）
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.22, 1.85, 1.95))
pupil_right = bpy.context.active_object
pupil_right.name = "Cat_Pupil_Right"
pupil_right.scale = (0.8, 0.5, 1.2)
pupil_right.data.materials.append(black_mat)

# ===== 鼻 =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, 1.85, 1.75))
nose = bpy.context.active_object
nose.name = "Cat_Nose"
nose.scale = (1.2, 0.8, 0.8)
nose.data.materials.append(pink_mat)

# ===== 口（笑顔のω形状） =====
# 左の口
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.08, 
    minor_radius=0.02, 
    location=(-0.08, 1.82, 1.65)
)
mouth_left = bpy.context.active_object
mouth_left.name = "Cat_Mouth_Left"
mouth_left.rotation_euler = (1.57, 0, 0.3)
mouth_left.scale = (1.0, 0.5, 1.0)
mouth_left.data.materials.append(pink_mat)

# 右の口
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.08, 
    minor_radius=0.02, 
    location=(0.08, 1.82, 1.65)
)
mouth_right = bpy.context.active_object
mouth_right.name = "Cat_Mouth_Right"
mouth_right.rotation_euler = (1.57, 0, -0.3)
mouth_right.scale = (1.0, 0.5, 1.0)
mouth_right.data.materials.append(pink_mat)

# ===== ひげ =====
def create_whisker(name, start_loc, rotation):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.01, depth=0.4, location=start_loc)
    whisker = bpy.context.active_object
    whisker.name = name
    whisker.rotation_euler = rotation
    whisker.data.materials.append(white_mat)
    return whisker

# 左のひげ
create_whisker("Cat_Whisker_L1", (-0.15, 1.9, 1.7), (0, 1.57, 0.2))
create_whisker("Cat_Whisker_L2", (-0.15, 1.9, 1.65), (0, 1.57, 0))
create_whisker("Cat_Whisker_L3", (-0.15, 1.9, 1.6), (0, 1.57, -0.2))

# 右のひげ
create_whisker("Cat_Whisker_R1", (0.15, 1.9, 1.7), (0, -1.57, -0.2))
create_whisker("Cat_Whisker_R2", (0.15, 1.9, 1.65), (0, -1.57, 0))
create_whisker("Cat_Whisker_R3", (0.15, 1.9, 1.6), (0, -1.57, 0.2))

# ===== 前足 =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(-0.5, 0.6, 0.3))
paw_front_left = bpy.context.active_object
paw_front_left.name = "Cat_Paw_Front_Left"
paw_front_left.scale = (0.8, 1.2, 0.6)
paw_front_left.data.materials.append(cat_mat)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(0.5, 0.6, 0.3))
paw_front_right = bpy.context.active_object
paw_front_right.name = "Cat_Paw_Front_Right"
paw_front_right.scale = (0.8, 1.2, 0.6)
paw_front_right.data.materials.append(cat_mat)

# ===== 後ろ足 =====
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(-0.5, -0.5, 0.35))
paw_back_left = bpy.context.active_object
paw_back_left.name = "Cat_Paw_Back_Left"
paw_back_left.scale = (0.9, 1.3, 0.7)
paw_back_left.data.materials.append(cat_mat)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0.5, -0.5, 0.35))
paw_back_right = bpy.context.active_object
paw_back_right.name = "Cat_Paw_Back_Right"
paw_back_right.scale = (0.9, 1.3, 0.7)
paw_back_right.data.materials.append(cat_mat)

# ===== しっぽ =====
bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=1.0, location=(0, -1.2, 1.2))
tail = bpy.context.active_object
tail.name = "Cat_Tail"
tail.rotation_euler = (0.8, 0, 0)
tail.data.materials.append(cat_mat)

# しっぽの先
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, -1.6, 1.7))
tail_tip = bpy.context.active_object
tail_tip.name = "Cat_Tail_Tip"
tail_tip.data.materials.append(cat_mat)

# ===== 床 =====
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "Floor"
floor_mat = create_material("FloorMat", (0.8, 0.9, 0.8, 1.0), 0.9)
floor.data.materials.append(floor_mat)

# ===== ライティング =====
# メインライト
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.active_object
sun.name = "Sun_Light"
sun.data.energy = 3
sun.data.color = (1.0, 0.95, 0.9)

# フィルライト
bpy.ops.object.light_add(type='AREA', location=(-3, 3, 5))
fill_light = bpy.context.active_object
fill_light.name = "Fill_Light"
fill_light.data.energy = 100
fill_light.data.color = (0.9, 0.95, 1.0)

# ===== カメラ =====
bpy.ops.object.camera_add(location=(4, -4, 3))
camera = bpy.context.active_object
camera.name = "Cat_Camera"
camera.rotation_euler = (1.1, 0, 0.8)

# カメラをアクティブに設定
bpy.context.scene.camera = camera

# ===== 全てのオブジェクトを選択解除 =====
bpy.ops.object.select_all(action='DESELECT')

# 頭を選択してアクティブに
head.select_set(True)
bpy.context.view_layer.objects.active = head

print("かわいいにゃんこが完成しました！🐱")
'''
    
    result = send_command(sock, "execute_code", {"code": cat_code})
    print(f"にゃんこ作成: {result}")
    
    sock.close()
    print("\n✨ かわいいにゃんこの作成が完了しました！ ✨")
    print("Blenderでレンダリングして確認してください。")

if __name__ == "__main__":
    create_cute_cat()
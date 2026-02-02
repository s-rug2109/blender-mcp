#!/usr/bin/env python3
import socket
import json

def send_command_to_blender(code):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(60)
    sock.connect(('localhost', 9876))
    sock.sendall(json.dumps({'type': 'execute_code', 'params': {'code': code}}).encode())
    result = sock.recv(65536).decode()
    sock.close()
    return result

code = """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath='/Users/takanoseiya/blender-mcp/bop-buildingA-3dmodel.glb')
print('=== Objects ===')
for obj in bpy.data.objects:
    p = obj.parent.name if obj.parent else 'None'
    print(f'{obj.name} | {obj.type} | parent: {p}')
print(f'Total: {len(bpy.data.objects)}')
"""

print(send_command_to_blender(code))
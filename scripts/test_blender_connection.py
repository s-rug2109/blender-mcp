#!/usr/bin/env python3
import socket
import json

def send_command_to_blender(command_type, params=None):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 9876))
        
        command = {
            'type': command_type,
            'params': params or {}
        }
        
        sock.sendall(json.dumps(command).encode('utf-8'))
        response = sock.recv(8192)
        sock.close()
        
        return json.loads(response.decode('utf-8'))
    except socket.timeout:
        return {'error': 'Connection timeout - Blenderアドオンが起動していない可能性があります'}
    except ConnectionRefusedError:
        return {'error': 'Connection refused - Blenderアドオンが起動していない可能性があります。BlenderでConnect to MCP serverボタンをクリックしてください'}
    except Exception as e:
        return {'error': str(e)}

if __name__ == '__main__':
    print("Blenderとの接続をテスト中...")
    result = send_command_to_blender('get_scene_info')
    print(json.dumps(result, indent=2, ensure_ascii=False))

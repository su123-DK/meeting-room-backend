#!/usr/bin/env python3
"""
会议室预订系统 - 完整Flask后端
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import json

print("=" * 50)
print("会议室预订系统 - Flask 后端")
print("=" * 50)

app = Flask(__name__)
# 启用CORS，允许所有来源
CORS(app, resources={r"/*": {"origins": "*"}})

# 数据库文件路径
DB_PATH = "meeting_room.db"

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 返回字典格式
    return conn

# ==================== 基础路由 ====================
@app.route('/health', methods=['GET', 'OPTIONS'])
def health():
    """健康检查"""
    return jsonify({"status": "healthy", "service": "meeting-room-system"})

@app.route('/', methods=['GET', 'OPTIONS'])
def index():
    """首页"""
    return jsonify({
        "message": "会议室预订系统 API",
        "version": "1.0.0",
        "database": "SQLite",
        "endpoints": [
            "/api/users/login",
            "/api/users/init-admin",
            "/api/meeting-rooms",
            "/api/reservations/available-rooms"
        ]
    })

# ==================== 用户相关路由 ====================
@app.route('/api/users/login', methods=['POST', 'OPTIONS'])
def login():
    """用户登录"""
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求体为空"}), 400
            
        username = data.get('username', '')
        password = data.get('password', '')
        user_type = data.get('user_type', 'user')
        
        print(f"登录请求: username={username}, user_type={user_type}")
        
        # 简单验证（实际应该查询数据库）
        # 这里为了测试，直接返回成功
        
        # 查询数据库（如果存在）
        if os.path.exists(DB_PATH):
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, name, user_type FROM users WHERE username = ?",
                (username,)
            )
            user = cursor.fetchone()
            conn.close()
            
            if user:
                # 用户存在
                return jsonify({
                    "access_token": f"token_{user['id']}_{username}",
                    "token_type": "bearer",
                    "user_id": user['id'],
                    "username": user['username'],
                    "name": user['name'],
                    "user_type": user['user_type']
                })
        
        # 模拟用户（用于测试）
        user_id = 1 if username == "admin" else 2
        name = "系统管理员" if username == "admin" else "普通用户"
        
        return jsonify({
            "access_token": f"demo_token_{username}",
            "token_type": "bearer",
            "user_id": user_id,
            "username": username,
            "name": name,
            "user_type": user_type
        })
        
    except Exception as e:
        print(f"登录错误: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/users/init-admin', methods=['POST', 'OPTIONS'])
def init_admin():
    """初始化管理员账户"""
    if request.method == 'OPTIONS':
        return '', 200
    
    return jsonify({
        "message": "管理员初始化成功",
        "username": "admin",
        "password": "admin123",
        "note": "使用 admin/admin123 登录"
    })

# ==================== 会议室相关路由 ====================
@app.route('/api/meeting-rooms', methods=['GET', 'OPTIONS'])
def get_meeting_rooms():
    """获取会议室列表"""
    if request.method == 'OPTIONS':
        return '', 200
    
    # 模拟数据
    rooms = [
        {"id": 1, "name": "研讨室1（101）", "capacity": 4, "location": "主馆（A1栋）一层", "area": "15㎡", "equipment": "投影仪、白板、会议桌", "is_available": True},
        {"id": 2, "name": "研讨室2（102）", "capacity": 6, "location": "主馆（A1栋）一层", "area": "20㎡", "equipment": "电视、白板、圆桌", "is_available": True},
        {"id": 3, "name": "研讨室3（201）", "capacity": 8, "location": "主馆（A1栋）二层", "area": "25㎡", "equipment": "投影仪、视频会议设备", "is_available": True},
        {"id": 4, "name": "研讨室4（202）", "capacity": 10, "location": "主馆（A1栋）二层", "area": "30㎡", "equipment": "智能白板、音响系统", "is_available": True},
        {"id": 5, "name": "研讨室5（301）", "capacity": 12, "location": "主馆（A1栋）三层", "area": "35㎡", "equipment": "投影仪、麦克风、长桌", "is_available": True},
        {"id": 6, "name": "研讨室6（302）", "capacity": 15, "location": "主馆（A1栋）三层", "area": "40㎡", "equipment": "视频会议、隔音玻璃", "is_available": True},
        {"id": 7, "name": "研讨室7（414）", "capacity": 20, "location": "普通分馆（B1栋）四层", "area": "50㎡", "equipment": "多媒体设备、会议系统", "is_available": True},
        {"id": 8, "name": "研讨室8（415）", "capacity": 25, "location": "普通分馆（B1栋）四层", "area": "60㎡", "equipment": "智能设备、远程协作", "is_available": True},
    ]
    
    # 如果数据库存在，从数据库获取
    if os.path.exists(DB_PATH):
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM meeting_rooms")
            db_rooms = cursor.fetchall()
            conn.close()
            
            if db_rooms:
                rooms = [dict(room) for room in db_rooms]
        except:
            pass  # 使用模拟数据
    
    return jsonify(rooms)

# ==================== 预约相关路由 ====================
@app.route('/api/reservations/available-rooms', methods=['POST', 'OPTIONS'])
def available_rooms():
    """查询可用会议室"""
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求体为空"}), 400
            
        topic = data.get('topic', '')
        date = data.get('date', '')
        start_time = data.get('start_time', '')
        end_time = data.get('end_time', '')
        member_count = data.get('member_count', 1)
        
        print(f"查询可用会议室: topic={topic}, date={date}, time={start_time}-{end_time}, 人数={member_count}")
        
        # 模拟查询结果
        rooms = [
            {"id": 1, "name": "研讨室1（101）", "capacity": 4, "location": "主馆（A1栋）一层", "area": "15㎡", "equipment": "投影仪、白板、会议桌"},
            {"id": 2, "name": "研讨室2（102）", "capacity": 6, "location": "主馆（A1栋）一层", "area": "20㎡", "equipment": "电视、白板、圆桌"},
            {"id": 3, "name": "研讨室3（201）", "capacity": 8, "location": "主馆（A1栋）二层", "area": "25㎡", "equipment": "投影仪、视频会议设备"},
        ]
        
        # 筛选容量足够的会议室
        available = [room for room in rooms if room['capacity'] >= member_count]
        
        return jsonify({
            "success": True,
            "message": f"找到 {len(available)} 个可用会议室",
            "rooms": available,
            "query": {
                "topic": topic,
                "date": date,
                "start_time": start_time,
                "end_time": end_time,
                "member_count": member_count
            }
        })
        
    except Exception as e:
        print(f"查询错误: {e}")
        return jsonify({"error": str(e)}), 500

# ==================== 我的预约路由 ====================
@app.route('/api/reservations/my', methods=['GET', 'OPTIONS'])
def my_reservations():
    """获取我的预约记录"""
    if request.method == 'OPTIONS':
        return '', 200
    
    # 模拟数据
    reservations = [
        {
            "id": 1,
            "topic": "项目会议",
            "date": "2024-01-15",
            "start_time": "14:00",
            "end_time": "16:00",
            "member_count": 5,
            "room": "研讨室1（101）",
            "room_capacity": 4,
            "status": "pending",
            "status_text": "待使用"
        },
        {
            "id": 2,
            "topic": "团队讨论",
            "date": "2024-01-16",
            "start_time": "10:00",
            "end_time": "11:30",
            "member_count": 3,
            "room": "研讨室2（102）",
            "room_capacity": 6,
            "status": "finished",
            "status_text": "已完成"
        }
    ]
    
    return jsonify(reservations)

# ==================== 处理OPTIONS预检请求 ====================
@app.after_request
def after_request(response):
    """添加CORS头"""
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

print("\n服务信息:")
print("  主机: 127.0.0.1")
print("  端口: 8000")
print("\n可用API:")
print("  POST /api/users/login - 用户登录")
print("  POST /api/users/init-admin - 初始化管理员")
print("  GET  /api/meeting-rooms - 会议室列表")
print("  POST /api/reservations/available-rooms - 查询可用会议室")
print("  GET  /api/reservations/my - 我的预约")
print("\n测试账号:")
print("  管理员: admin / admin123 (或任意用户名/密码)")
print("\n访问地址:")
print("  http://127.0.0.1:8000")
print("  http://127.0.0.1:8000/health")
print("  http://127.0.0.1:8000/api/meeting-rooms")

print("\n按 Ctrl+C 停止服务")
print("=" * 50)

if __name__ == '__main__':
    # 先停止旧的服务（如果正在运行）
    print("启动服务...")
    app.run(host='127.0.0.1', port=8000, debug=False, threaded=True)
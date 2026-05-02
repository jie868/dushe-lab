"""
Vercel Serverless Function - 全站统计数据
"""

def main(request):
    """获取全站统计数据"""
    if request.method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": ""
        }
    
    # Vercel无状态环境，返回模拟数据
    # 实际生产环境建议接入免费数据库如Turso
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": '{"total_users": 0, "total_uses": 0, "note": "统计数据需要接入数据库"}'
    }

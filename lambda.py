import json
import pymysql
import os

# 建立全域的資料庫連線變數 (利用 Lambda 的 Execution Context 提升效能)
connection = None

def get_connection():
    global connection
    if connection is None:
        try:
            # 從環境變數讀取資料庫連線資訊
            connection = pymysql.connect(
                host=os.environ['DB_HOST'],
                user=os.environ['DB_USER'],
                password=os.environ['DB_PASSWORD'],
                database=os.environ['DB_NAME'],
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=5
            )
        except pymysql.MySQLError as e:
            print(f"資料庫連線失敗: {e}")
            raise e
    return connection

def lambda_handler(event, context):
    try:
        # 1. 取得資料庫連線
        conn = get_connection()
        
        # 2. 執行 SQL 查詢
        with conn.cursor() as cursor:
            sql = "SELECT id, name, department, email FROM employee_info"
            cursor.execute(sql)
            result = cursor.fetchall()
            
        # 3. 回傳成功結果 (包含 CORS Header，方便前端呼叫)
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            # ensure_ascii=False 確保中文能正常顯示
            'body': json.dumps({'status': 'success', 'data': result}, ensure_ascii=False)
        }
        
    except Exception as e:
        # 捕捉並回傳錯誤訊息，方便學生除錯 (例如 Timeout 或 Access Denied)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'status': 'error', 'message': str(e)}, ensure_ascii=False)
        }
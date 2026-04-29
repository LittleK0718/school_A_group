from flask import Flask, render_template_string
import requests
import os

app = Flask(__name__)

# 從環境變數取得 API 的網址 (預設給個提示文字)
# 學生應該在 EC2 啟動時設定 export API_URL="https://xxx.execute-api.us-east-1.amazonaws.com/prod/employees"
API_URL = os.environ.get('API_URL', '請在 EC2 設定 API_URL 環境變數')

# 內建一個簡單漂亮的 HTML 模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>企業員工資料查詢系統</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; padding: 20px; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        .btn { display: block; width: 200px; margin: 20px auto; padding: 10px; text-align: center; background-color: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        .btn:hover { background-color: #2980b9; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #34495e; color: white; }
        .error { color: #e74c3c; background: #fadbd8; padding: 10px; border-radius: 5px; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>👥 企業員工資料查詢系統</h1>
        <p style="text-align: center; color: #7f8c8d;">目前設定的 API_URL: <strong>{{ api_url }}</strong></p>
        
        <form method="POST" action="/">
            <button type="submit" class="btn">🚀 載入員工資料</button>
        </form>

        {% if error_msg %}
            <div class="error">
                <strong>系統發生錯誤：</strong><br>
                {{ error_msg }}
            </div>
        {% endif %}

        {% if employees %}
            <table>
                <thead>
                    <tr>
                        <th>員工編號</th>
                        <th>姓名</th>
                        <th>所屬部門</th>
                        <th>電子郵件</th>
                    </tr>
                </thead>
                <tbody>
                    {% for emp in employees %}
                    <tr>
                        <td>{{ emp.id }}</td>
                        <td>{{ emp.name }}</td>
                        <td>{{ emp.department }}</td>
                        <td>{{ emp.email }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    from flask import request
    
    employees = None
    error_msg = None

    if request.method == 'POST':
        if API_URL == '請在 EC2 設定 API_URL 環境變數':
            error_msg = "尚未設定後端 API 網址！請至 EC2 環境變數設定 API_URL。"
        else:
            try:
                # 向 Lambda / API Gateway 發送請求
                response = requests.get(API_URL, timeout=10)
                response.raise_for_status()
                
                # 解析回傳的 JSON
                data = response.json()
                if data.get('status') == 'success':
                    employees = data.get('data', [])
                else:
                    error_msg = f"API 回傳錯誤: {data.get('message', '未知錯誤')}"
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"無法連線至 API ({API_URL})。詳細錯誤：{str(e)}"

    return render_template_string(HTML_TEMPLATE, api_url=API_URL, employees=employees, error_msg=error_msg)

if __name__ == '__main__':
    # 讓 Flask 跑在 Port 80，這樣學生只要輸入 EC2 的 Public IP 就能看到網頁
    # 啟動指令：sudo python3 app.py
    app.run(host='0.0.0.0', port=80, debug=True)
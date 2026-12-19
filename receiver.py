from flask import Flask, request, jsonify
import json
import os
from datetime import datetime, timezone

app = Flask(__name__)

REPORT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-report.json')

@app.route('/report', methods=['POST'])
def receive_report():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    if 'execution_timestamp' not in data:
        data['execution_timestamp'] = datetime.now(timezone.utc).isoformat()

    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"[{datetime.now().isoformat()}] Report received: total={data.get('total')} passed={data.get('passed')} failed={data.get('failed')} status={data.get('overall_test_status')}")
    return jsonify({'status': 'success', 'message': 'Report saved'}), 200

@app.route('/', methods=['GET'])
def index():
    return jsonify({'status': 'Receiver running', 'report_file': REPORT_FILE})

if __name__ == '__main__':
    print(f'Receiver starting on 0.0.0.0:5001. Reports will be saved to: {REPORT_FILE}')
    app.run(host='0.0.0.0', port=5001, debug=False)

from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import copilot

client = TestClient(app)


def test_copilot_empty_message():
    assert client.post('/api/copilot/chat', json={'message': ''}).status_code == 422


def test_copilot_invalid_session():
    assert client.post('/api/copilot/chat', json={'message': 'test', 'session_id': 'bad'}).status_code == 422


def test_copilot_api_contract(monkeypatch):
    async def fake(request):
        return {'status':'success','session_id':'test','reply':'Verified mock', 'agents':['shipment_agent'], 'trace':[]}
    monkeypatch.setattr(copilot, 'run_turn', fake)
    response = client.post('/api/copilot/chat', json={'message':'List shipments'})
    assert response.status_code == 200
    assert response.json()['reply'] == 'Verified mock'

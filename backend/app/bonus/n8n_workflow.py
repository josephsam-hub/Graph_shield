# app/bonus/n8n_workflow.py - Visual Workflow Automation
from typing import Dict, Any
import httpx
import os
from datetime import datetime

class N8NWorkflowManager:
    def __init__(self):
        self.n8n_webhook_url = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook")
        self.notion_token = os.getenv("NOTION_TOKEN", "")
    
    async def trigger_fraud_workflow(self, account_data: Dict) -> bool:
        """Trigger n8n fraud detection workflow"""
        try:
            workflow_payload = {
                "account_id": account_data.get("account_id"),
                "risk_score": account_data.get("score"),
                "alert_level": account_data.get("alert_level"),
                "detectors_fired": account_data.get("detectors_fired", []),
                "ai_summary": account_data.get("ai_summary"),
                "timestamp": datetime.now().isoformat(),
                "priority": "HIGH" if account_data.get("alert_level") == "HIGH" else "MEDIUM"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.n8n_webhook_url,
                    json=workflow_payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"n8n workflow triggered successfully for account {account_data.get('account_id')}")
                    return True
                else:
                    print(f"Failed to trigger n8n workflow: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"n8n workflow trigger failed: {e}")
            return False
    
    async def log_to_notion(self, case_data: Dict) -> bool:
        """Log fraud case to Notion database"""
        if not self.notion_token:
            return False
        
        try:
            notion_payload = {
                "parent": {"database_id": os.getenv("NOTION_DATABASE_ID", "")},
                "properties": {
                    "Account ID": {"title": [{"text": {"content": case_data.get("account_id", "Unknown")}]},
                    "Risk Score": {"number": case_data.get("score", 0)},
                    "Alert Level": {"select": {"name": case_data.get("alert_level", "LOW")}},
                    "AI Analysis": {"rich_text": [{"text": {"content": case_data.get("ai_summary", "No analysis")}]},
                    "Patterns Detected": {"multi_select": [{"name": d.get("detector_name", "Unknown")} for d in case_data.get("detectors_fired", [])]},
                    "Status": {"select": {"name": "Under Investigation"}},
                    "Created Date": {"date": {"start": datetime.now().isoformat()}}
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.notion.com/v1/pages",
                    headers={
                        "Authorization": f"Bearer {self.notion_token}",
                        "Content-Type": "application/json",
                        "Notion-Version": "2022-06-28"
                    },
                    json=notion_payload,
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"Case logged to Notion successfully for account {case_data.get('account_id')}")
                    return True
                else:
                    print(f"Failed to log to Notion: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"Notion logging failed: {e}")
            return False
    
    def get_workflow_status(self) -> Dict:
        """Get current workflow status from n8n"""
        import asyncio
        try:
            async def _fetch():
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{self.n8n_webhook_url}/status", timeout=5)
                    return response.json() if response.status_code == 200 else {"status": "unknown", "error": f"HTTP {response.status_code}"}
            return asyncio.run(_fetch())
        except Exception as e:
            return {"status": "error", "message": str(e)}

# Singleton instance
n8n_workflow = N8NWorkflowManager()

async def trigger_complete_fraud_pipeline(account_data: Dict):
    """Trigger complete fraud detection pipeline"""
    # 1. Trigger n8n workflow
    workflow_success = await n8n_workflow.trigger_fraud_workflow(account_data)
    
    # 2. Log to Notion for audit trail
    notion_success = await n8n_workflow.log_to_notion(account_data)
    
    # 3. Send email alert
    from app.bonus.resend_alerts import send_urgent_alert
    email_success = await send_urgent_alert(account_data)
    
    return {
        "workflow_triggered": workflow_success,
        "notion_logged": notion_success,
        "email_sent": email_success,
        "overall_success": workflow_success and notion_success and email_success
    }

def get_pipeline_status() -> Dict:
    """Get status of complete fraud pipeline"""
    return n8n_workflow.get_workflow_status()

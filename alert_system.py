

import smtplib
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

# Use project config (ALERT_EMAIL_*, SMTP_* or SENDGRID_API_KEY in env.txt / .env)
from config import (
    ALERT_EMAIL_TO,
    ALERT_EMAIL_FROM,
    SMTP_HOST,
    SMTP_PORT,
    SMTP_USER,
    SMTP_PASSWORD,
    SENDGRID_API_KEY,
    ACS_CONNECTION_STRING,
    ACS_PHONE_NUMBER,
    ALERT_SMS_RECIPIENT,
)


def _get_alert_config() -> Dict[str, Any]:
    """Build alert config from project config (SendGrid or SMTP)."""
    to_list = [e.strip() for e in (ALERT_EMAIL_TO or "").split(",") if e.strip()]
    sendgrid_ok = bool((SENDGRID_API_KEY or "").strip() and to_list)
    smtp_ok = bool(SMTP_HOST and SMTP_USER and (SMTP_PASSWORD or "").strip() and to_list)
    sms_enabled = bool((ACS_CONNECTION_STRING or "").strip() and (ACS_PHONE_NUMBER or "").strip())
    email_enabled = sendgrid_ok or smtp_ok
    return {
        "enabled": email_enabled or sms_enabled,
        "methods": ["email", "sms", "file", "console"],
        "email": {
            "enabled": email_enabled,
            "sendgrid_api_key": (SENDGRID_API_KEY or "").strip(),
            "smtp_server": SMTP_HOST or "smtp.gmail.com",
            "smtp_port": SMTP_PORT or 587,
            "username": SMTP_USER or ALERT_EMAIL_FROM or "",
            "password": SMTP_PASSWORD or "",
            "from_email": ALERT_EMAIL_FROM or SMTP_USER or "",
            "to_emails": to_list if to_list else [ALERT_EMAIL_FROM or ""],
        },
        "sms": {
            "enabled": bool((ACS_CONNECTION_STRING or "").strip() and (ACS_PHONE_NUMBER or "").strip()),
            "connection_string": (ACS_CONNECTION_STRING or "").strip(),
            "from_number": (ACS_PHONE_NUMBER or "").strip(),
            "to_number": (ALERT_SMS_RECIPIENT or "").strip(),
        },
        "file": {
            "enabled": True,
            "directory": "alerts",
        },
    }


class AlertSystem:
    """Alert and notification system for inventory events. Uses your email from config."""

    def __init__(self):
        """Initialize the alert system from config (your email)."""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.alert_config = _get_alert_config()
        self.alert_history: Dict[str, float] = {}
        self.alert_cooldown = 3600  # 1 hour cooldown per product
        self.alert_methods = {
            "email": self._send_email_alert,
            "sms": self._send_sms_alert,
            "file": self._write_file_alert,
            "console": self._print_console_alert,
        }
        self.logger.info("Alert system initialized (ACS SMS + SendGrid email)")

    def send_alerts(self, alerts: List[Dict[str, Any]]) -> None:
        """Send alerts using configured methods (your email for email alerts)."""
        if not alerts:
            return
        filtered_alerts = self._filter_alerts_by_cooldown(alerts)
        if not filtered_alerts:
            self.logger.debug("All alerts filtered due to cooldown")
            return
        enabled_methods = self.alert_config.get("methods", ["console"])
        for method in enabled_methods:
            if method in self.alert_methods:
                try:
                    self.alert_methods[method](filtered_alerts)
                    self.logger.info(f"Alerts sent via {method}")
                except Exception as e:
                    self.logger.error(f"Failed to send alerts via {method}: {e}")
        self._update_alert_history(filtered_alerts)

    def _filter_alerts_by_cooldown(self, alerts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter alerts based on cooldown period."""
        current_time = datetime.now().timestamp()
        filtered = []
        for alert in alerts:
            alert_key = f"{alert.get('product_id', '')}_{alert.get('type', '')}"
            last_time = self.alert_history.get(alert_key, 0)
            if current_time - last_time >= self.alert_cooldown:
                filtered.append(alert)
        return filtered

    def _update_alert_history(self, alerts: List[Dict[str, Any]]) -> None:
        """Update alert history with sent alerts."""
        current_time = datetime.now().timestamp()
        for alert in alerts:
            alert_key = f"{alert.get('product_id', '')}_{alert.get('type', '')}"
            self.alert_history[alert_key] = current_time
        cutoff_time = current_time - 86400
        self.alert_history = {k: t for k, t in self.alert_history.items() if t >= cutoff_time}

    def _send_email_alert(self, alerts: List[Dict[str, Any]]) -> None:
        """Send alerts via email (SendGrid if SENDGRID_API_KEY set, else SMTP)."""
        email_config = self.alert_config.get("email", {})
        if not email_config.get("enabled", False):
            self.logger.debug("Email alerts disabled (check ALERT_EMAIL_TO, SENDGRID_API_KEY or SMTP_* in env)")
            return
        from_email = email_config.get("from_email", "") or ALERT_EMAIL_FROM or SMTP_USER or ""
        to_emails = email_config.get("to_emails", []) or [e.strip() for e in (ALERT_EMAIL_TO or "").split(",") if e.strip()]
        if not to_emails:
            self.logger.warning("No ALERT_EMAIL_TO configured; skip email.")
            return
        subject = f"Inventory Alert - {len(alerts)} Issues Detected"
        body_html = self._create_email_body(alerts)

        sendgrid_key = (email_config.get("sendgrid_api_key", "") or (SENDGRID_API_KEY or "").strip())

        if sendgrid_key:
            try:
                from sendgrid import SendGridAPIClient
                from sendgrid.helpers.mail import Mail
                # Force verified sender for SendGrid to avoid 403 Forbidden
                verified_sender = "mlansari@strategya2ai.com"
                message = Mail(
                    from_email=verified_sender,
                    to_emails=to_emails,
                    subject=subject,
                    plain_text_content=body_html.replace("<br>", "\n").replace("</p>", "\n")[:2000],
                    html_content=body_html,
                )
                sg = SendGridAPIClient(sendgrid_key)
                response = sg.send(message)
                if response and getattr(response, "status_code", 0) in (200, 201, 202):
                    self.logger.info(f"✅ Email alert sent to {to_emails} (SendGrid)")
                    return
                self.logger.error(f"❌ SendGrid error: Status {getattr(response, 'status_code', 'unknown')}")
                return # Stop here if SendGrid was intended
            except Exception as e:
                self.logger.error(f"❌ SendGrid Exception: {e}")
                return # Stop here if SendGrid was intended

        try:
            msg = MIMEMultipart()
            msg["From"] = from_email
            msg["To"] = ", ".join(to_emails)
            msg["Subject"] = subject
            msg.attach(MIMEText(body_html, "html", "utf-8"))
            smtp_server = email_config.get("smtp_server", "") or SMTP_HOST
            smtp_port = int(email_config.get("smtp_port", 587) or SMTP_PORT)
            username = email_config.get("username", "") or SMTP_USER
            password = email_config.get("password", "") or SMTP_PASSWORD
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(username, password)
            server.sendmail(from_email, to_emails, msg.as_string())
            server.quit()
            self.logger.info(f"Email alert sent to {to_emails}")
        except Exception as e:
            self.logger.error(f"Failed to send email alert: {e}")
            raise

    def _send_sms_alert(self, alerts: List[Dict[str, Any]]) -> None:
        """Send alerts via Azure Communication Services SMS."""
        sms_config = self.alert_config.get("sms", {})
        if not sms_config.get("enabled", False):
            self.logger.debug("SMS alerts disabled (check ACS_CONNECTION_STRING/PHONE_NUMBER in env)")
            return
        to_number = sms_config.get("to_number", "")
        if not to_number:
            self.logger.warning("No ALERT_SMS_RECIPIENT configured; skip SMS.")
            return

        try:
            from azure.communication.sms import SmsClient
            client = SmsClient.from_connection_string(sms_config["connection_string"])
            message = (
                f"🚨 FruitMaster Alert: {len(alerts)} issue(s) detected.\n"
                f"First issue: {alerts[0].get('product_name', 'Product')} ({alerts[0].get('type', 'alert')})\n"
                "Check dashboard for details."
            )
            responses = client.send(
                from_=sms_config["from_number"],
                to=to_number,
                message=message,
                enable_delivery_report=True,
                tag="FruitMasterAlert"
            )
            for r in responses:
                if r.successful:
                    self.logger.info(f"✅ SMS alert sent to {to_number}")
                    return
            self.logger.error(f"❌ SMS delivery failed for {to_number}")
        except Exception as e:
            self.logger.error(f"Failed to send SMS alert: {e}")
            raise

    def _create_email_body(self, alerts: List[Dict[str, Any]]) -> str:
        """Create HTML email body for alerts."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                .alert {{ margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .low-stock {{ background-color: #fff3cd; border-left: 4px solid #ffc107; }}
                .missing {{ background-color: #f8d7da; border-left: 4px solid #dc3545; }}
                .misplaced {{ background-color: #d1ecf1; border-left: 4px solid #17a2b8; }}
                .product-name {{ font-weight: bold; color: #495057; }}
                .details {{ margin-top: 5px; color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>🏪 Smart Shelf Inventory Alert</h2>
                <p><strong>Time:</strong> {timestamp}</p>
                <p><strong>Total Alerts:</strong> {len(alerts)}</p>
            </div>
        """
        alert_groups: Dict[str, List[Dict]] = {}
        for alert in alerts:
            t = alert.get("type", "alert")
            alert_groups.setdefault(t, []).append(alert)
        for alert_type, group_alerts in alert_groups.items():
            type_title = alert_type.replace("_", " ").title()
            html += f"<h3>{type_title} Alerts ({len(group_alerts)})</h3>"
            for alert in group_alerts:
                css_class = alert_type.replace("_", "-")
                html += f'<div class="alert {css_class}">'
                html += f'<div class="product-name">{alert.get("product_name", "Product")}</div>'
                html += '<div class="details">'
                if alert_type == "low_stock":
                    html += f"Current Stock: {alert.get('current_count', '?')} / Minimum: {alert.get('min_stock', '?')}"
                elif alert_type == "missing":
                    html += f"Location: {alert.get('location', 'Unknown')}"
                elif alert_type == "misplaced":
                    html += f"Found in: {alert.get('found_location', 'Unknown')} | Should be in: {alert.get('expected_location', 'Unknown')}"
                html += "</div></div>"
        html += """
            <div style="margin-top: 30px; padding: 15px; background-color: #e9ecef; border-radius: 5px;">
                <p style="margin: 0; color: #6c757d; font-size: 12px;">
                    This alert was generated by the Smart Shelf Inventory Tracker. Configure your email in env.txt: ALERT_EMAIL_FROM, ALERT_EMAIL_TO, SMTP_HOST, SMTP_USER, SMTP_PASSWORD.
                </p>
            </div>
        </body>
        </html>
        """
        return html

    def _write_file_alert(self, alerts: List[Dict[str, Any]]) -> None:
        """Write alerts to file."""
        file_config = self.alert_config.get("file", {})
        if not file_config.get("enabled", True):
            return
        alerts_dir = Path(file_config.get("directory", "alerts"))
        alerts_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = alerts_dir / f"inventory_alerts_{timestamp}.json"
        alert_data = {"timestamp": datetime.now().isoformat(), "total_alerts": len(alerts), "alerts": alerts}
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(alert_data, f, indent=2, ensure_ascii=False, default=str)
        self.logger.info(f"Alerts written to {filename}")

    def _print_console_alert(self, alerts: List[Dict[str, Any]]) -> None:
        """Print alerts to console."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n{'='*60}\n🚨 INVENTORY ALERT - {timestamp}\n{'='*60}\nTotal alerts: {len(alerts)}\n")
        alert_groups: Dict[str, List[Dict]] = {}
        for alert in alerts:
            t = alert.get("type", "alert")
            alert_groups.setdefault(t, []).append(alert)
        icons = {"low_stock": "⚠️", "missing": "❌", "misplaced": "🔄", "theft": "🚨"}
        for alert_type, group_alerts in alert_groups.items():
            type_title = alert_type.replace("_", " ").title()
            icon = icons.get(alert_type, "📢")
            print(f"{icon} {type_title} ({len(group_alerts)}):\n" + "-" * 40)
            for alert in group_alerts:
                print(f"  • {alert.get('product_name', '?')} (ID: {alert.get('product_id', '?')})")
                if alert_type == "low_stock":
                    print(f"    Stock: {alert.get('current_count')} / Min: {alert.get('min_stock')}")
                elif alert_type == "missing":
                    print(f"    Location: {alert.get('location')}")
                elif alert_type == "misplaced":
                    print(f"    Found: {alert.get('found_location')} | Expected: {alert.get('expected_location')}")
                print()
        print(f"{'='*60}\n")

    def test_alert_system(self) -> bool:
        """Test the alert system with a dummy alert (sends to your email if configured)."""
        test_alert = [{
            "type": "low_stock",
            "product_id": "test_001",
            "product_name": "Test Product",
            "current_count": 2,
            "min_stock": 5,
        }]
        try:
            self.send_alerts(test_alert)
            self.logger.info("Alert system test completed successfully")
            return True
        except Exception as e:
            self.logger.error(f"Alert system test failed: {e}")
            return False


# Singleton for easy use
_alert_system: Optional[AlertSystem] = None


def get_alert_system() -> AlertSystem:
    """Get or create the alert system instance (uses your email from config)."""
    global _alert_system
    if _alert_system is None:
        _alert_system = AlertSystem()
    return _alert_system
